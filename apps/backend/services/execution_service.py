"""Módulo de serviço de execuções de otimização.

Este módulo é responsável por:
- Criar execuções em estado 'em_fila' e enfileirar o trabalho no Celery
- Validar pré-condições de negócio (usuário existente, ausência de execução ativa)
- Persistir o task_id do Celery na execução criada
- Concluir execuções existentes, consolidando métricas de resultados
- Calcular métricas agregadas a partir das linhas de resultado

Exemplo de uso:
    >>> service = ExecutionService(pool)
    >>> resultado = await service.create_and_run(payload)
"""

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
    """Coordena o ciclo de vida de execuções de otimização.

    Esta classe é responsável por validar pré-condições, criar execuções,
    enfileirá-las no Celery e consolidar métricas quando concluídas. Usa
    transações de banco para garantir consistência entre as validações e a
    criação da execução.

    Attributes:
        pool (asyncpg.Pool): Pool de conexões com o banco de dados PostgreSQL.
        optimization_service (OptimizationService): Serviço auxiliar de
            otimização; instanciado por padrão quando não fornecido.
    """

    def __init__(self, pool: asyncpg.Pool, optimization_service: OptimizationService | None = None):
        """Inicializa o serviço com o pool de banco e dependências.

        Args:
            pool (asyncpg.Pool): Pool de conexões com o banco de dados.
            optimization_service (OptimizationService | None, optional):
                Serviço de otimização a injetar. Quando None, uma instância
                padrão de OptimizationService é criada. Defaults to None.
        """
        self.pool = pool
        self.optimization_service = optimization_service or OptimizationService()

    async def create_and_run(self, payload: ExecutionCreate, solver: str = "bounded_simplex", data_path: str | None = None) -> dict:
        """Cria uma execução enfileirada e dispara o trabalho no Celery.

        Valida que o usuário existe e que não há execução ativa, cria o
        registro em estado 'em_fila' dentro de uma transação, monta o payload
        do worker (incluindo execucao_id para rastreabilidade) e envia a
        tarefa para a fila 'otimizacao'. Por fim, persiste o task_id retornado.

        Args:
            payload (ExecutionCreate): Dados da execução (usuário, parâmetros,
                base de origem e hash).
            solver (str, optional): Identificador do solver a utilizar.
                Defaults to "bounded_simplex".
            data_path (str | None, optional): Caminho do arquivo de dados;
                quando None, usa o caminho padrão das configurações e o
                dataset 'mock'. Defaults to None.

        Returns:
            dict: Dicionário com 'execucao_id', 'task_id' e 'status' ('em_fila').

        Raises:
            HTTPException: 404 se o usuário não existir; 409 se o usuário já
                possuir execução em fila ou em execução (incluindo violação de
                unicidade no banco).
        """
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
        """Conclui uma execução existente consolidando suas métricas.

        Verifica que a execução pertence ao usuário, calcula as métricas a
        partir dos resultados persistidos, marca a execução como concluída e
        atualiza o dashboard agregado. Toda a operação ocorre em uma
        transação para garantir consistência.

        Args:
            execucao_id (int): ID da execução a concluir.
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            dict: Registro da execução concluída com as métricas aplicadas.

        Raises:
            HTTPException: 404 se a execução não existir ou não pertencer ao
                usuário.
        """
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
        """Calcula métricas agregadas a partir das linhas de resultado.

        Agrega contagens de clientes (entrada, elegíveis, aprovados) e somas
        de valor objetivo (LP) e lucro realizado (apenas aprovados).

        Args:
            results (list[dict]): Linhas de resultado por cliente.
            elapsed (Decimal): Tempo de execução em segundos.

        Returns:
            dict: Métricas agregadas com chaves 'num_clientes_entrada',
            'num_clientes_elegiveis', 'num_clientes_aprovados',
            'tempo_execucao_seg', 'valor_objetivo_lp' e
            'lucro_total_realizado'.
        """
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
