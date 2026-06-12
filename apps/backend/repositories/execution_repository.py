from decimal import Decimal

import asyncpg


EXECUTION_COLUMNS = """
    execucao_id, usuario_id, file_id, timestamp_inicio, timestamp_fim, status,
    parametros, base_origem, base_hash, num_clientes_entrada,
    num_clientes_elegiveis, num_clientes_aprovados, tempo_execucao_seg,
    valor_objetivo_lp, lucro_total_realizado, mensagem_erro,
    solver, tempo_execucao_ms, num_iteracoes
"""


class ExecutionRepository:
    def __init__(self, connection: asyncpg.Connection):
        self.connection = connection

    async def has_active_for_user(self, usuario_id: int) -> bool:
        return await self.connection.fetchval(
            """
            SELECT EXISTS (
                SELECT 1 FROM execucoes
                WHERE usuario_id = $1 AND status IN ('em_fila', 'em_execucao')
            )
            """,
            usuario_id,
        )

    async def create(self, usuario_id: int, parametros: dict, base_origem: str | None, base_hash: str | None) -> dict:
        row = await self.connection.fetchrow(
            f"""
            INSERT INTO execucoes (
                usuario_id,
                status,
                timestamp_inicio,
                parametros,
                base_origem,
                base_hash
            )
            VALUES ($1, 'em_execucao', NOW(), $2::jsonb, $3, $4)
            RETURNING {EXECUTION_COLUMNS}
            """,
            usuario_id,
            parametros,
            base_origem,
            base_hash,
        )
        return dict(row)

    async def create_enqueued(self, usuario_id: int, parametros: dict, base_origem: str | None, base_hash: str | None, solver: str = "bounded_simplex") -> dict:
        row = await self.connection.fetchrow(
            f"""
            INSERT INTO execucoes (
                usuario_id,
                status,
                timestamp_enfileirado,
                parametros,
                base_origem,
                base_hash,
                solver
            )
            VALUES ($1, 'em_fila', NOW(), $2::jsonb, $3, $4, $5)
            RETURNING {EXECUTION_COLUMNS}
            """,
            usuario_id,
            parametros,
            base_origem,
            base_hash,
            solver,
        )
        return dict(row)

    async def update_task_id(self, execucao_id: int, task_id: str) -> None:
        await self.connection.execute(
            """
            UPDATE execucoes
            SET task_id = $2
            WHERE execucao_id = $1
            """,
            execucao_id,
            task_id,
        )

    async def list_by_user(self, usuario_id: int, limit: int, offset: int) -> list[dict]:
        rows = await self.connection.fetch(
            f"""
            SELECT {EXECUTION_COLUMNS}
            FROM execucoes
            WHERE usuario_id = $1
            ORDER BY timestamp_inicio DESC
            LIMIT $2 OFFSET $3
            """,
            usuario_id,
            limit,
            offset,
        )
        return [dict(row) for row in rows]

    async def get_for_user(self, execucao_id: int, usuario_id: int) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            SELECT {EXECUTION_COLUMNS}
            FROM execucoes
            WHERE execucao_id = $1 AND usuario_id = $2
            """,
            execucao_id,
            usuario_id,
        )
        return dict(row) if row else None

    async def get_latest_for_user(self, usuario_id: int) -> dict | None:
        # Regra do schema: a view de execução mais recente nunca deve ser consultada sem usuario_id.
        row = await self.connection.fetchrow(
            f"""
            SELECT {EXECUTION_COLUMNS}
            FROM execucao_mais_recente
            WHERE usuario_id = $1
            """,
            usuario_id,
        )
        return dict(row) if row else None

    async def complete(
        self,
        execucao_id: int,
        usuario_id: int,
        *,
        num_clientes_entrada: int,
        num_clientes_elegiveis: int,
        num_clientes_aprovados: int,
        tempo_execucao_seg: Decimal,
        valor_objetivo_lp: Decimal,
        lucro_total_realizado: Decimal,
    ) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            UPDATE execucoes
            SET status = 'concluida',
                timestamp_fim = NOW(),
                num_clientes_entrada = $3,
                num_clientes_elegiveis = $4,
                num_clientes_aprovados = $5,
                tempo_execucao_seg = $6,
                valor_objetivo_lp = $7,
                lucro_total_realizado = $8,
                mensagem_erro = NULL
            WHERE execucao_id = $1 AND usuario_id = $2
            RETURNING {EXECUTION_COLUMNS}
            """,
            execucao_id,
            usuario_id,
            num_clientes_entrada,
            num_clientes_elegiveis,
            num_clientes_aprovados,
            tempo_execucao_seg,
            valor_objetivo_lp,
            lucro_total_realizado,
        )
        return dict(row) if row else None

    async def fail(self, execucao_id: int, usuario_id: int, mensagem_erro: str) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            UPDATE execucoes
            SET status = 'falhou',
                timestamp_fim = NOW(),
                mensagem_erro = $3
            WHERE execucao_id = $1 AND usuario_id = $2
            RETURNING {EXECUTION_COLUMNS}
            """,
            execucao_id,
            usuario_id,
            mensagem_erro,
        )
        return dict(row) if row else None

    async def delete(self, execucao_id: int, usuario_id: int) -> bool:
        result = await self.connection.execute(
            """
            DELETE FROM execucoes
            WHERE execucao_id = $1 AND usuario_id = $2
            """,
            execucao_id,
            usuario_id,
        )
        return result == "DELETE 1"

    async def refresh_dashboard(self) -> None:
        # A materialized view resume métricas consumidas pelo dashboard.
        await self.connection.execute("REFRESH MATERIALIZED VIEW dashboard_execucao")
