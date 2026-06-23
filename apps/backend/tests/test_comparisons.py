"""Testes dos endpoints de comparação e da filtragem do dashboard.

Estes testes verificam:
  1. O dashboard exclui execuções que fazem parte de comparações.
  2. POST /comparisons envia primary_execucao_id e cria as execuções de ambos os solvers.
  3. GET /comparisons/by-execucao/{id} também faz match por primary_execucao_id.
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_row(**kwargs):
    """Retorna um MagicMock que se comporta como um Record do asyncpg."""
    row = MagicMock()
    row.__getitem__ = lambda self, k: kwargs[k]
    row.keys = lambda: list(kwargs.keys())
    for k, v in kwargs.items():
        setattr(row, k, v)
    return row


# ---------------------------------------------------------------------------
# Dashboard filter — comparison executions must be excluded
# ---------------------------------------------------------------------------

class TestDashboardExcludesComparisonExecutions:
    """Verifica que list_by_user exclui execuções referenciadas por comparações."""

    @pytest.mark.asyncio
    async def test_query_contains_not_in_filter(self):
        """Verifica que o SQL enviado ao banco contém a cláusula de exclusão NOT IN referenciando comparacoes."""
        from apps.backend.repositories.dashboard_repository import DashboardRepository

        captured_queries = []

        class _Conn:
            """Conexão simulada que captura as queries passadas a fetch."""

            async def fetch(self, query, *args):
                """Registra a query recebida e retorna lista vazia."""
                captured_queries.append(query)
                return []

        repo = DashboardRepository(_Conn())
        await repo.list_by_user(usuario_id=1, limit=50, offset=0)

        assert captured_queries, "fetch was never called"
        sql = captured_queries[0].lower()
        assert "not in" in sql, "Query must exclude comparison executions"
        assert "comparacoes" in sql, "Exclusion must reference the comparacoes table"

    @pytest.mark.asyncio
    async def test_latest_by_user_also_excludes(self):
        """Verifica que latest_by_user também exclui execuções de comparação via NOT IN comparacoes."""
        from apps.backend.repositories.dashboard_repository import DashboardRepository

        captured_queries = []

        class _Conn:
            """Conexão simulada que captura as queries passadas a fetchrow."""

            async def fetchrow(self, query, *args):
                """Registra a query recebida e retorna None."""
                captured_queries.append(query)
                return None

        repo = DashboardRepository(_Conn())
        await repo.latest_by_user(usuario_id=1)

        assert captured_queries
        sql = captured_queries[0].lower()
        assert "not in" in sql
        assert "comparacoes" in sql


# ---------------------------------------------------------------------------
# Comparison repository — get_comparacao_by_execucao matches primary_execucao_id
# ---------------------------------------------------------------------------

class TestGetComparacaoByExecucao:
    """Verifica que get_comparacao_by_execucao localiza a comparação por id bounded, ortools OU primary."""

    @pytest.mark.asyncio
    async def test_query_matches_bounded_or_ortools_or_primary(self):
        """Verifica que a query filtra por execucao_bounded_id, execucao_ortools_id e primary_execucao_id."""
        from apps.backend.repositories.comparison_repository import get_comparacao_by_execucao

        captured = {}

        class _Conn:
            """Conexão simulada que captura a query e os argumentos de fetchrow."""

            async def fetchrow(self, query, execucao_id, usuario_id):
                """Registra a query e os parâmetros recebidos e retorna None."""
                captured["query"] = query
                captured["execucao_id"] = execucao_id
                captured["usuario_id"] = usuario_id
                return None

        await get_comparacao_by_execucao(_Conn(), execucao_id=55, usuario_id=1)

        sql = captured["query"].lower()
        assert "execucao_bounded_id" in sql
        assert "execucao_ortools_id" in sql
        assert "primary_execucao_id" in sql, "Must also match by primary execution id"
        assert captured["execucao_id"] == 55
        assert captured["usuario_id"] == 1


# ---------------------------------------------------------------------------
# insert_comparacao — must store primary_execucao_id
# ---------------------------------------------------------------------------

class TestInsertComparacao:
    """Verifica que insert_comparacao persiste o primary_execucao_id da comparação."""

    @pytest.mark.asyncio
    async def test_insert_stores_primary_execucao_id(self):
        """Verifica que insert_comparacao inclui primary_execucao_id no SQL e retorna o id gerado."""
        from apps.backend.repositories.comparison_repository import insert_comparacao

        captured = {}

        class _Conn:
            """Conexão simulada que captura a query e os argumentos de fetchval."""

            async def fetchval(self, query, u_id, b_id, o_id, p_id):
                """Registra a query e os parâmetros recebidos e retorna o id 42."""
                captured.update(dict(query=query, u=u_id, b=b_id, o=o_id, p=p_id))
                return 42

        result = await insert_comparacao(_Conn(), usuario_id=1,
                                          exec_bounded_id=10, exec_ortools_id=11,
                                          primary_execucao_id=99)

        assert result == 42
        assert "primary_execucao_id" in captured["query"].lower()
        assert captured["p"] == 99
