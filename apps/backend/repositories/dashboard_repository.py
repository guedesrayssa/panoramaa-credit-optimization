"""Módulo de acesso a dados de métricas de dashboard.

Este módulo é responsável por:
- Consultar a materialized view ``dashboard_execucao``, que consolida as
  métricas agregadas de cada execução de otimização (lucro, exposição,
  taxa de aprovação, PD média, etc.)
- Listar execuções de um usuário e obter a execução mais recente
- Recuperar as métricas de uma execução específica

As consultas excluem execuções que fazem parte de comparações (presentes na
tabela ``comparacoes``), pois estas têm fluxo de visualização próprio, e
sempre filtram por ``usuario_id`` para isolamento entre usuários.
"""

import asyncpg


# Colunas de métricas expostas pelo dashboard; centralizadas para manter as
# três consultas (lista, mais recente e por execução) com o mesmo SELECT.
DASHBOARD_COLUMNS = """
    execucao_id, usuario_id, timestamp_inicio, valor_objetivo_lp,
    lucro_total_realizado, custo_pos_processamento, total_clientes,
    total_aprovados, total_rejeitados, taxa_aprovacao_pct, exposicao_total,
    limite_medio, pd_media_carteira,
    (SELECT e.solver FROM execucoes e WHERE e.execucao_id = dashboard_execucao.execucao_id) AS solver
"""


class DashboardRepository:
    """Repositório de leitura das métricas agregadas de dashboard.

    Encapsula o acesso à materialized view ``dashboard_execucao``, expondo
    consultas paginadas por usuário, da execução mais recente e de uma
    execução pontual. Não realiza escritas: a view é atualizada pelo
    ``ExecutionRepository.refresh_dashboard``.

    Attributes:
        connection (asyncpg.Connection): Conexão ativa com o banco usada para
            executar as consultas.
    """

    def __init__(self, connection: asyncpg.Connection):
        """Inicializa o repositório com uma conexão de banco.

        Args:
            connection (asyncpg.Connection): Conexão asyncpg ativa que será
                usada por todos os métodos da instância.
        """
        self.connection = connection

    async def list_by_user(self, usuario_id: int, limit: int, offset: int) -> list[dict]:
        """Lista as métricas de dashboard das execuções de um usuário.

        Consulta a view ``dashboard_execucao`` filtrando pelo usuário e
        excluindo execuções que participam de comparações. Os resultados são
        ordenados do mais recente para o mais antigo e paginados.

        Args:
            usuario_id (int): ID do usuário dono das execuções.
            limit (int): Número máximo de registros a retornar.
            offset (int): Quantidade de registros a pular (paginação).

        Returns:
            list[dict]: Lista de dicionários com as métricas de cada execução;
            vazia se o usuário não tiver execuções elegíveis.
        """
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
        """Obtém as métricas da execução mais recente de um usuário.

        Consulta a view ``dashboard_execucao`` filtrando pelo usuário e
        excluindo execuções que participam de comparações, ordenando do mais
        recente para o mais antigo e retornando apenas a primeira.

        Args:
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            dict | None: Dicionário com as métricas da execução mais recente,
            ou None se o usuário não tiver execuções elegíveis.
        """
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
        """Obtém as métricas de dashboard de uma execução específica.

        Consulta a view ``dashboard_execucao`` por ID de execução, exigindo
        que pertença ao usuário informado (isolamento entre usuários).

        Args:
            execucao_id (int): ID da execução a consultar.
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            dict | None: Dicionário com as métricas da execução, ou None se a
            execução não existir ou não pertencer ao usuário.
        """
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
