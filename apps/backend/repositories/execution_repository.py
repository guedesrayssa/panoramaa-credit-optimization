"""Módulo de acesso a dados de execuções de otimização.

Este módulo é responsável por:
- Persistir execuções de otimização na tabela ``execucoes`` (criação direta
  ou enfileirada para processamento assíncrono)
- Controlar o ciclo de vida da execução: enfileiramento, associação ao task_id
  do worker, conclusão com métricas e falha com mensagem de erro
- Consultar execuções de um usuário (lista paginada, por ID, mais recente)
- Verificar se o usuário já possui execução ativa (em fila ou em execução)
- Atualizar a materialized view ``dashboard_execucao`` consumida pelo dashboard

Todas as consultas e mutações filtram por ``usuario_id`` para garantir
isolamento de dados entre usuários.
"""

from decimal import Decimal

import asyncpg


# Colunas da execução retornadas pelas consultas e cláusulas RETURNING;
# centralizadas para manter o mesmo conjunto de campos em todas as operações.
EXECUTION_COLUMNS = """
    execucao_id, usuario_id, file_id, timestamp_inicio, timestamp_fim, status,
    parametros, base_origem, base_hash, num_clientes_entrada,
    num_clientes_elegiveis, num_clientes_aprovados, tempo_execucao_seg,
    valor_objetivo_lp, lucro_total_realizado, mensagem_erro,
    solver, tempo_execucao_ms, num_iteracoes
"""


class ExecutionRepository:
    """Repositório de persistência e consulta de execuções de otimização.

    Encapsula o acesso à tabela ``execucoes`` e às views derivadas,
    gerenciando o ciclo de vida completo de uma execução (criação,
    enfileiramento, conclusão, falha e exclusão) e as consultas associadas.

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

    async def has_active_for_user(self, usuario_id: int) -> bool:
        """Verifica se o usuário possui alguma execução ativa.

        Usa ``EXISTS`` para checar se há execução em status ``'em_fila'`` ou
        ``'em_execucao'``, permitindo barrar o disparo de novas execuções
        enquanto outra está em andamento.

        Args:
            usuario_id (int): ID do usuário a verificar.

        Returns:
            bool: True se houver ao menos uma execução ativa, False caso
            contrário.
        """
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
        """Cria uma execução já em andamento (status 'em_execucao').

        Insere a execução com ``timestamp_inicio`` igual a ``NOW()`` e os
        parâmetros serializados como JSONB, retornando a linha criada. Usada no
        fluxo de execução síncrona (sem fila).

        Args:
            usuario_id (int): ID do usuário dono da execução.
            parametros (dict): Parâmetros de otimização (gravados como JSONB).
            base_origem (str | None): Origem da base de dados de entrada, ou
                None se não informada.
            base_hash (str | None): Hash da base de entrada para rastreio, ou
                None se não informado.

        Returns:
            dict: Dicionário com os campos da execução recém-criada.
        """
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
        """Cria uma execução enfileirada (status 'em_fila').

        Insere a execução com ``timestamp_enfileirado`` igual a ``NOW()``, os
        parâmetros como JSONB e o solver escolhido, retornando a linha criada.
        Usada no fluxo assíncrono, antes do worker assumir o processamento.

        Args:
            usuario_id (int): ID do usuário dono da execução.
            parametros (dict): Parâmetros de otimização (gravados como JSONB).
            base_origem (str | None): Origem da base de dados de entrada, ou
                None se não informada.
            base_hash (str | None): Hash da base de entrada para rastreio, ou
                None se não informado.
            solver (str, optional): Identificador do solver a utilizar.
                Defaults to "bounded_simplex".

        Returns:
            dict: Dicionário com os campos da execução recém-criada.
        """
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
        """Associa o identificador da tarefa do worker à execução.

        Atualiza o campo ``task_id`` da execução com o ID retornado pela fila
        de processamento (ex.: Celery), permitindo rastrear o andamento da
        tarefa assíncrona.

        Args:
            execucao_id (int): ID da execução a atualizar.
            task_id (str): Identificador da tarefa no worker/fila.

        Returns:
            None: A função apenas executa o UPDATE, sem retornar dados.
        """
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
        """Lista as execuções de um usuário de forma paginada.

        Consulta a tabela ``execucoes`` filtrando pelo usuário, ordenando do
        início mais recente para o mais antigo.

        Args:
            usuario_id (int): ID do usuário dono das execuções.
            limit (int): Número máximo de registros a retornar.
            offset (int): Quantidade de registros a pular (paginação).

        Returns:
            list[dict]: Lista de dicionários com as execuções; vazia se o
            usuário não tiver execuções.
        """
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
        """Obtém uma execução específica pertencente a um usuário.

        Consulta a tabela ``execucoes`` por ID, exigindo que pertença ao
        usuário informado (isolamento entre usuários).

        Args:
            execucao_id (int): ID da execução a consultar.
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            dict | None: Dicionário com os campos da execução, ou None se a
            execução não existir ou não pertencer ao usuário.
        """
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
        """Obtém a execução mais recente de um usuário.

        Consulta a view ``execucao_mais_recente``, que já resolve qual é a
        última execução por usuário.

        Args:
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            dict | None: Dicionário com os campos da execução mais recente, ou
            None se o usuário não tiver execuções.
        """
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
        """Conclui uma execução gravando suas métricas finais.

        Atualiza a execução para o status ``'concluida'``, registra o
        ``timestamp_fim`` e grava as métricas resultantes da otimização,
        limpando qualquer mensagem de erro anterior. Exige que a execução
        pertença ao usuário (isolamento).

        Args:
            execucao_id (int): ID da execução a concluir.
            usuario_id (int): ID do usuário dono da execução.
            num_clientes_entrada (int): Total de clientes na base de entrada.
            num_clientes_elegiveis (int): Total de clientes elegíveis.
            num_clientes_aprovados (int): Total de clientes aprovados.
            tempo_execucao_seg (Decimal): Tempo de execução em segundos.
            valor_objetivo_lp (Decimal): Valor da função objetivo do LP.
            lucro_total_realizado (Decimal): Lucro total realizado.

        Returns:
            dict | None: Dicionário com a execução atualizada, ou None se a
            execução não existir ou não pertencer ao usuário.

        Note:
            Os parâmetros de métricas são keyword-only (após o ``*``).
        """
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
        """Marca uma execução como falha registrando a mensagem de erro.

        Atualiza a execução para o status ``'falhou'``, define o
        ``timestamp_fim`` e grava a mensagem de erro. Exige que a execução
        pertença ao usuário (isolamento).

        Args:
            execucao_id (int): ID da execução a marcar como falha.
            usuario_id (int): ID do usuário dono da execução.
            mensagem_erro (str): Descrição do erro ocorrido.

        Returns:
            dict | None: Dicionário com a execução atualizada, ou None se a
            execução não existir ou não pertencer ao usuário.
        """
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
        """Exclui uma execução pertencente a um usuário.

        Remove a execução da tabela ``execucoes`` desde que pertença ao
        usuário, inferindo o sucesso pela tag de comando retornada pelo
        asyncpg (``"DELETE 1"`` indica exatamente uma linha removida).

        Args:
            execucao_id (int): ID da execução a excluir.
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            bool: True se exatamente uma execução foi removida, False se nada
            foi excluído (inexistente ou de outro usuário).
        """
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
        """Atualiza a materialized view de métricas do dashboard.

        Executa ``REFRESH MATERIALIZED VIEW dashboard_execucao`` para
        recalcular as métricas agregadas após mudanças nas execuções. Deve ser
        chamado quando os dados subjacentes mudam (ex.: após concluir uma
        execução), pois a view não se atualiza sozinha.

        Returns:
            None: A função apenas dispara o refresh, sem retornar dados.
        """
        # A materialized view resume métricas consumidas pelo dashboard.
        await self.connection.execute("REFRESH MATERIALIZED VIEW dashboard_execucao")
