"""
Tests for comparison endpoints and dashboard filtering.
These tests verify:
  1. Dashboard excludes executions that are part of comparacoes
  2. POST /comparisons sends primary_execucao_id and creates both solver executions
  3. GET /comparisons/by-execucao/{id} also matches on primary_execucao_id
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_row(**kwargs):
    """Return a MagicMock that behaves like an asyncpg Record."""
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
    """Verify that list_by_user excludes executions referenced by comparacoes."""

    @pytest.mark.asyncio
    async def test_query_contains_not_in_filter(self):
        """The SQL sent to the DB must contain the NOT IN exclusion clause."""
        from apps.backend.repositories.dashboard_repository import DashboardRepository

        captured_queries = []

        class _Conn:
            async def fetch(self, query, *args):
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
        """latest_by_user must also exclude comparison executions."""
        from apps.backend.repositories.dashboard_repository import DashboardRepository

        captured_queries = []

        class _Conn:
            async def fetchrow(self, query, *args):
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
    """get_comparacao_by_execucao must find a comparacao by either bounded, ortools, OR primary id."""

    @pytest.mark.asyncio
    async def test_query_matches_bounded_or_ortools_or_primary(self):
        from apps.backend.repositories.comparison_repository import get_comparacao_by_execucao

        captured = {}

        class _Conn:
            async def fetchrow(self, query, execucao_id, usuario_id):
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
    @pytest.mark.asyncio
    async def test_insert_stores_primary_execucao_id(self):
        from apps.backend.repositories.comparison_repository import insert_comparacao

        captured = {}

        class _Conn:
            async def fetchval(self, query, u_id, b_id, o_id, p_id):
                captured.update(dict(query=query, u=u_id, b=b_id, o=o_id, p=p_id))
                return 42

        result = await insert_comparacao(_Conn(), usuario_id=1,
                                          exec_bounded_id=10, exec_ortools_id=11,
                                          primary_execucao_id=99)

        assert result == 42
        assert "primary_execucao_id" in captured["query"].lower()
        assert captured["p"] == 99
