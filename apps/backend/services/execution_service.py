from decimal import Decimal
from time import perf_counter

import asyncpg
from fastapi import HTTPException, status

from ..repositories.execution_repository import ExecutionRepository
from ..repositories.result_repository import ResultRepository
from ..repositories.user_repository import UserRepository
from ..schemas.executions import ExecutionCreate
from .optimization_service import OptimizationService


class ExecutionService:
    def __init__(self, pool: asyncpg.Pool, optimization_service: OptimizationService | None = None):
        self.pool = pool
        self.optimization_service = optimization_service or OptimizationService()

    async def create_and_run(self, payload: ExecutionCreate) -> dict:
        # Primeiro grava a execução como em andamento para respeitar o índice único por usuário.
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
                    execution = await executions.create(
                        payload.usuario_id,
                        payload.parametros,
                        payload.base_origem,
                        payload.base_hash,
                    )
                except asyncpg.exceptions.UniqueViolationError as exc:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Usuário já possui execução em_fila ou em_execucao.",
                    ) from exc

        start = perf_counter()
        try:
            # Nesta entrega o solver é mockado, mas o contrato já é o mesmo da tabela resultados.
            results = await self.optimization_service.run_optimization(execution["execucao_id"], payload.parametros)
            elapsed = Decimal(str(round(perf_counter() - start, 2)))
            metrics = self._metrics_from_results(results, elapsed)

            async with self.pool.acquire() as connection:
                async with connection.transaction():
                    # Resultados e conclusão ficam na mesma transação para evitar execução parcial.
                    result_repo = ResultRepository(connection)
                    execution_repo = ExecutionRepository(connection)
                    await result_repo.insert_many(results)
                    completed = await execution_repo.complete(
                        execution["execucao_id"],
                        payload.usuario_id,
                        **metrics,
                    )
                    await execution_repo.refresh_dashboard()
                    return completed
        except Exception as exc:
            async with self.pool.acquire() as connection:
                async with connection.transaction():
                    failed = await ExecutionRepository(connection).fail(
                        execution["execucao_id"],
                        payload.usuario_id,
                        str(exc),
                    )
            if isinstance(exc, HTTPException):
                raise exc
            # A falha fica persistida para rastreabilidade operacional.
            return failed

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
