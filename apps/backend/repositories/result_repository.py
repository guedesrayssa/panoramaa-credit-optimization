from decimal import Decimal
from typing import Any

import asyncpg


RESULT_COLUMNS = """
    r.execucao_id, r.cliente_id, r.pd_original, r.pd_recalibrada, r.faixa_pd,
    r.alpha, r.lgd, r.retorno_esperado, r.pi_unit, r.p, r.l_otimo_lp,
    r.l_final, r.lucro_lp, r.lucro_realizado, r.elegivel, r.aprovado,
    r.motivo_rejeicao
"""


class ResultRepository:
    def __init__(self, connection: asyncpg.Connection):
        self.connection = connection

    async def insert_many(self, results: list[dict[str, Any]]) -> None:
        if not results:
            return
        await self.connection.executemany(
            """
            INSERT INTO resultados (
                execucao_id, cliente_id, pd_original, pd_recalibrada, faixa_pd,
                alpha, lgd, retorno_esperado, pi_unit, p, l_otimo_lp, l_final,
                lucro_lp, lucro_realizado, elegivel, aprovado, motivo_rejeicao
            )
            VALUES (
                $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12,
                $13, $14, $15, $16, $17
            )
            """,
            [
                (
                    item["execucao_id"],
                    item["cliente_id"],
                    item["pd_original"],
                    item["pd_recalibrada"],
                    item.get("faixa_pd"),
                    item["alpha"],
                    item.get("lgd"),
                    item.get("retorno_esperado"),
                    item.get("pi_unit"),
                    item.get("p"),
                    item.get("l_otimo_lp"),
                    item.get("l_final"),
                    item.get("lucro_lp"),
                    item.get("lucro_realizado"),
                    item.get("elegivel", True),
                    item.get("aprovado", False),
                    item.get("motivo_rejeicao"),
                )
                for item in results
            ],
        )

    async def list_for_execution(
        self,
        execucao_id: int,
        usuario_id: int,
        limit: int,
        offset: int,
        aprovado: bool | None = None,
    ) -> list[dict]:
        approved_filter = "" if aprovado is None else "AND r.aprovado = $5"
        args: list[Any] = [execucao_id, usuario_id, limit, offset]
        if aprovado is not None:
            args.append(aprovado)
        # O JOIN com execucoes garante que a execução consultada pertence ao usuario_id informado.
        rows = await self.connection.fetch(
            f"""
            SELECT {RESULT_COLUMNS}
            FROM resultados r
            JOIN execucoes e USING (execucao_id)
            WHERE r.execucao_id = $1 AND e.usuario_id = $2
            {approved_filter}
            ORDER BY r.cliente_id
            LIMIT $3 OFFSET $4
            """,
            *args,
        )
        return [dict(row) for row in rows]

    async def get_client(self, execucao_id: int, usuario_id: int, cliente_id: str) -> dict | None:
        row = await self.connection.fetchrow(
            f"""
            SELECT {RESULT_COLUMNS}
            FROM resultados r
            JOIN execucoes e USING (execucao_id)
            WHERE r.execucao_id = $1
              AND e.usuario_id = $2
              AND r.cliente_id = $3
            """,
            execucao_id,
            usuario_id,
            cliente_id,
        )
        return dict(row) if row else None

    async def latest_for_user(self, usuario_id: int, limit: int, offset: int) -> list[dict]:
        # A view de últimos resultados é sempre revalidada pela execução do usuário.
        rows = await self.connection.fetch(
            f"""
            SELECT {RESULT_COLUMNS}
            FROM resultados_ultima_execucao r
            JOIN execucoes e USING (execucao_id)
            WHERE e.usuario_id = $1
            ORDER BY r.cliente_id
            LIMIT $2 OFFSET $3
            """,
            usuario_id,
            limit,
            offset,
        )
        return [dict(row) for row in rows]

    async def metrics_for_execution(self, execucao_id: int, usuario_id: int) -> dict | None:
        row = await self.connection.fetchrow(
            """
            SELECT
                COUNT(*)::int AS num_clientes_entrada,
                COUNT(*) FILTER (WHERE elegivel)::int AS num_clientes_elegiveis,
                COUNT(*) FILTER (WHERE aprovado)::int AS num_clientes_aprovados,
                COALESCE(SUM(lucro_lp), 0)::numeric AS valor_objetivo_lp,
                COALESCE(SUM(lucro_realizado) FILTER (WHERE aprovado), 0)::numeric AS lucro_total_realizado
            FROM resultados r
            JOIN execucoes e USING (execucao_id)
            WHERE r.execucao_id = $1 AND e.usuario_id = $2
            """,
            execucao_id,
            usuario_id,
        )
        return dict(row) if row else None

    async def export_rows(self, execucao_id: int, usuario_id: int, approved_only: bool = False) -> list[dict]:
        approved_filter = "AND r.aprovado = TRUE" if approved_only else ""
        rows = await self.connection.fetch(
            f"""
            SELECT {RESULT_COLUMNS}
            FROM resultados r
            JOIN execucoes e USING (execucao_id)
            WHERE r.execucao_id = $1 AND e.usuario_id = $2
            {approved_filter}
            ORDER BY r.cliente_id
            """,
            execucao_id,
            usuario_id,
        )
        return [dict(row) for row in rows]
