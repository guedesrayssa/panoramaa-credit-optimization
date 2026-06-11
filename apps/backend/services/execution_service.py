from decimal import Decimal
from time import perf_counter

import asyncpg
from fastapi import HTTPException, status

from ..repositories.execution_repository import ExecutionRepository
from ..repositories.result_repository import ResultRepository
from ..repositories.user_repository import UserRepository
from ..schemas.executions import ExecutionCreate
from .optimization_service import OptimizationService
from apps.algoritmo.worker import celery_app
from apps.backend.core.config import get_settings


class ExecutionService:
    def __init__(self, pool: asyncpg.Pool, optimization_service: OptimizationService | None = None):
        self.pool = pool
        self.optimization_service = optimization_service or OptimizationService()

    async def create_and_run(self, payload: ExecutionCreate, solver: str = "bounded_simplex", data_path: str | None = None) -> dict:
        # Criar execução em estado 'em_fila' e enfileirar o trabalho no Celery.
        async with self.pool.acquire() as connection:
            async with connection.transaction():
                users = UserRepository(connection)
                if not await users.get(payload.usuario_id):
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")
                executions = ExecutionRepository(connection)
                if await executions.has_active_for_user(payload.usuario_id):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Usuário já possui execução em_fila ou em_execucao.",
                    )
                try:
                    execution = await executions.create_enqueued(
                        payload.usuario_id,
                        payload.parametros,
                        payload.base_origem,
                        payload.base_hash,
                        solver,
                    )
                except asyncpg.exceptions.UniqueViolationError as exc:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Usuário já possui execução em_fila ou em_execucao.",
                    ) from exc

        # Monta o payload para o worker — inclui execucao_id para rastreabilidade.
        settings = get_settings()
        task_payload = {
            "execucao_id": execution["execucao_id"],
            "solver":      solver,
            "params": payload.parametros,
            "dataset": "file" if data_path else "mock",
            "data_path": data_path or settings.data_path,
            "base_origem": payload.base_origem,
            "base_hash": payload.base_hash,
        }

        result = celery_app.send_task(
            "algoritmo.run_optimization",
            args=[task_payload],
            queue="otimizacao",
        )
        task_id = result.id

        # Persiste task_id na execução criada
        async with self.pool.acquire() as connection:
            await ExecutionRepository(connection).update_task_id(execution["execucao_id"], task_id)

        return {"execucao_id": execution["execucao_id"], "task_id": task_id, "status": "em_fila"}

    async def complete_existing(self, execucao_id: int, usuario_id: int) -> dict:
        async with self.pool.acquire() as connection:
            async with connection.transaction():
                executions = ExecutionRepository(connection)
                if not await executions.get_for_user(execucao_id, usuario_id):
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução não encontrada.")
                metrics = await ResultRepository(connection).metrics_for_execution(execucao_id, usuario_id)
                completed = await executions.complete(
                    execucao_id,
                    usuario_id,
                    num_clientes_entrada=metrics["num_clientes_entrada"],
                    num_clientes_elegiveis=metrics["num_clientes_elegiveis"],
                    num_clientes_aprovados=metrics["num_clientes_aprovados"],
                    tempo_execucao_seg=Decimal("0.00"),
                    valor_objetivo_lp=metrics["valor_objetivo_lp"],
                    lucro_total_realizado=metrics["lucro_total_realizado"],
                )
                await executions.refresh_dashboard()
                return completed

    @staticmethod
    def _metrics_from_results(results: list[dict], elapsed: Decimal) -> dict:
        return {
            "num_clientes_entrada": len(results),
            "num_clientes_elegiveis": sum(1 for item in results if item["elegivel"]),
            "num_clientes_aprovados": sum(1 for item in results if item["aprovado"]),
            "tempo_execucao_seg": elapsed,
            "valor_objetivo_lp": sum((item["lucro_lp"] for item in results), Decimal("0.0000")),
            "lucro_total_realizado": sum(
                (item["lucro_realizado"] for item in results if item["aprovado"]),
                Decimal("0.0000"),
            ),
        }
