"""Módulo de acesso a dados de resultados por cliente das execuções.

Este módulo é responsável por:
- Persistir em lote os resultados por cliente de uma execução na tabela
  ``resultados`` (PD, alpha, limites, lucro, elegibilidade, aprovação, etc.)
- Listar resultados de uma execução com paginação e filtro por aprovação
- Consultar o resultado de um cliente específico
- Listar os resultados da última execução de um usuário
- Calcular métricas agregadas de uma execução (contagens e somatórios)
- Exportar todas as linhas de uma execução (opcionalmente só aprovados)

As consultas fazem JOIN com ``execucoes`` filtrando por ``usuario_id``, de
modo que o usuário só acessa resultados de execuções próprias.
"""

from decimal import Decimal
from typing import Any

import asyncpg


# Colunas de resultado (prefixadas com alias ``r``) compartilhadas pelas
# consultas que fazem JOIN entre ``resultados`` e ``execucoes``.
RESULT_COLUMNS = """
    r.execucao_id, r.cliente_id, r.pd_original, r.pd_recalibrada, r.faixa_pd,
    r.alpha, r.lgd, r.retorno_esperado, r.pi_unit, r.p, r.l_otimo_lp,
    r.l_final, r.lucro_lp, r.lucro_realizado, r.elegivel, r.aprovado,
    r.motivo_rejeicao
"""


class ResultRepository:
    """Repositório de persistência e consulta de resultados por cliente.

    Encapsula o acesso à tabela ``resultados`` e à view
    ``resultados_ultima_execucao``, oferecendo inserção em lote, consultas
    paginadas/filtradas, agregação de métricas e exportação. Todas as leituras
    validam a propriedade da execução via JOIN com ``execucoes``.

    Attributes:
        connection (asyncpg.Connection): Conexão ativa com o banco usada para
            executar as consultas e mutações.
    """

    def __init__(self, connection: asyncpg.Connection):
        """Inicializa o repositório com uma conexão de banco.

        Args:
            connection (asyncpg.Connection): Conexão asyncpg ativa que será
                usada por todos os métodos da instância.
        """
        self.connection = connection

    async def insert_many(self, results: list[dict[str, Any]]) -> None:
        """Insere em lote os resultados por cliente de uma execução.

        Usa ``executemany`` para inserir todas as linhas em uma única chamada,
        extraindo de cada dicionário os campos esperados. Campos opcionais são
        lidos com ``.get`` (default None) e ``elegivel``/``aprovado`` têm
        defaults True/False, respectivamente. Faz early return se a lista
        estiver vazia, evitando uma chamada desnecessária ao banco.

        Args:
            results (list[dict[str, Any]]): Lista de resultados; cada item deve
                conter ao menos ``execucao_id``, ``cliente_id``,
                ``pd_original``, ``pd_recalibrada`` e ``alpha``.

        Returns:
            None: A função apenas executa as inserções, sem retornar dados.
        """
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
        """Lista os resultados de uma execução, paginados e filtráveis.

        Consulta os resultados da execução (validando a posse via JOIN com
        ``execucoes``), ordenando por ``cliente_id`` e aplicando paginação.
        Quando ``aprovado`` é informado, adiciona dinamicamente o filtro por
        status de aprovação como parâmetro extra, evitando interpolação de
        valores na query.

        Args:
            execucao_id (int): ID da execução cujos resultados serão listados.
            usuario_id (int): ID do usuário dono da execução.
            limit (int): Número máximo de registros a retornar.
            offset (int): Quantidade de registros a pular (paginação).
            aprovado (bool | None, optional): Se True/False, filtra por
                clientes aprovados/rejeitados; se None, não filtra. Defaults to
                None.

        Returns:
            list[dict]: Lista de dicionários com os resultados; vazia se não
            houver linhas ou a execução não pertencer ao usuário.
        """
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
        """Obtém o resultado de um cliente em uma execução.

        Consulta a linha de resultado correspondente ao cliente na execução,
        validando a posse da execução via JOIN com ``execucoes``.

        Args:
            execucao_id (int): ID da execução.
            usuario_id (int): ID do usuário dono da execução.
            cliente_id (str): Identificador do cliente.

        Returns:
            dict | None: Dicionário com o resultado do cliente, ou None se não
            existir ou a execução não pertencer ao usuário.
        """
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
        """Lista os resultados da última execução de um usuário.

        Consulta a view ``resultados_ultima_execucao`` (que já isola a execução
        mais recente), validando a posse via JOIN com ``execucoes`` e
        ordenando por ``cliente_id`` com paginação.

        Args:
            usuario_id (int): ID do usuário dono da última execução.
            limit (int): Número máximo de registros a retornar.
            offset (int): Quantidade de registros a pular (paginação).

        Returns:
            list[dict]: Lista de dicionários com os resultados; vazia se o
            usuário não tiver resultados.
        """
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
        """Calcula métricas agregadas dos resultados de uma execução.

        Agrega as linhas de ``resultados`` para a execução, computando o total
        de clientes de entrada, elegíveis e aprovados (via ``FILTER``), além do
        valor objetivo do LP e do lucro total realizado (somente aprovados),
        usando ``COALESCE`` para garantir zero na ausência de linhas. A posse é
        validada via JOIN com ``execucoes``.

        Args:
            execucao_id (int): ID da execução a agregar.
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            dict | None: Dicionário com as métricas agregadas, ou None se a
            execução não pertencer ao usuário.

        Note:
            Mesmo sem linhas em ``resultados``, o agregado retorna contagens
            zeradas; o None ocorre quando a execução não é do usuário.
        """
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
        """Recupera todas as linhas de resultado de uma execução para exportação.

        Diferente de ``list_for_execution``, não pagina: retorna o conjunto
        completo ordenado por ``cliente_id``, opcionalmente restrito aos
        clientes aprovados. A posse é validada via JOIN com ``execucoes``.

        Args:
            execucao_id (int): ID da execução a exportar.
            usuario_id (int): ID do usuário dono da execução.
            approved_only (bool, optional): Se True, exporta apenas clientes
                aprovados. Defaults to False.

        Returns:
            list[dict]: Lista de dicionários com todas as linhas; vazia se não
            houver resultados ou a execução não pertencer ao usuário.
        """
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
