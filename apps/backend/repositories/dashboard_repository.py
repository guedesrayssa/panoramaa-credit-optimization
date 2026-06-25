import asyncpg


DASHBOARD_COLUMNS = """
    execucao_id, usuario_id, timestamp_inicio, valor_objetivo_lp,
    lucro_total_realizado, custo_pos_processamento, total_clientes,
    total_aprovados, total_rejeitados, taxa_aprovacao_pct, exposicao_total,
    limite_medio, pd_media_carteira,
    (SELECT e.solver FROM execucoes e WHERE e.execucao_id = dashboard_execucao.execucao_id) AS solver
"""


class DashboardRepository:
    def __init__(self, connection: asyncpg.Connection):
        self.connection = connection

    async def list_by_user(self, usuario_id: int, limit: int, offset: int) -> list[dict]:
        rows = await self.connection.fetch(
            f"""
            SELECT {DASHBOARD_COLUMNS}
            FROM dashboard_execucao
            WHERE usuario_id = $1
              AND execucao_id NOT IN (
                SELECT execucao_bounded_id FROM comparacoes
                UNION
                SELECT execucao_ortools_id FROM comparacoes
              )
            ORDER BY timestamp_inicio DESC NULLS LAST
            LIMIT $2 OFFSET $3
            """,
            usuario_id,
            limit,
            offset,
        )
        return [dict(row) for row in rows]

    async def latest_by_user(self, usuario_id: int) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            SELECT {DASHBOARD_COLUMNS}
            FROM dashboard_execucao
            WHERE usuario_id = $1
              AND execucao_id NOT IN (
                SELECT execucao_bounded_id FROM comparacoes
                UNION
                SELECT execucao_ortools_id FROM comparacoes
              )
            ORDER BY timestamp_inicio DESC NULLS LAST
            LIMIT 1
            """,
            usuario_id,
        )
        return dict(row) if row else None

    async def get_execution(self, execucao_id: int, usuario_id: int) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            SELECT {DASHBOARD_COLUMNS}
            FROM dashboard_execucao
            WHERE execucao_id = $1 AND usuario_id = $2
            """,
            execucao_id,
            usuario_id,
        )
        return dict(row) if row else None
