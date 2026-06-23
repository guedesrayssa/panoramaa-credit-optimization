"""Módulo de acesso a dados de comparações de execuções de otimização.

Este módulo é responsável por:
- Persistir comparações entre execuções (solver bounded simplex vs. OR-Tools)
  na tabela ``comparacoes``
- Consultar uma comparação por seu ID ou pela execução associada,
  combinando os dados das execuções comparadas (status, valor objetivo,
  tempo de execução e número de iterações)
- Consolidar o resultado de uma comparação com os deltas de objetivo e tempo

Diferente dos demais repositórios, expõe funções de nível de módulo que
recebem a conexão asyncpg explicitamente como primeiro argumento.

Exemplo de uso:
    >>> from comparison_repository import insert_comparacao, get_comparacao
    >>> comp_id = await insert_comparacao(conn, 1, 10, 11)
    >>> comparacao = await get_comparacao(conn, comp_id, usuario_id=1)
"""


async def insert_comparacao(conn, usuario_id: int,
                             exec_bounded_id: int,
                             exec_ortools_id: int,
                             primary_execucao_id: int = None) -> int:
    """Cria uma comparação entre duas execuções e retorna seu ID.

    Insere uma linha em ``comparacoes`` associando as execuções dos dois
    solvers ao usuário e devolve o identificador gerado pelo banco.

    Args:
        conn: Conexão asyncpg ativa usada para executar a query.
        usuario_id (int): ID do usuário dono da comparação.
        exec_bounded_id (int): ID da execução resolvida pelo bounded simplex.
        exec_ortools_id (int): ID da execução resolvida pelo OR-Tools.
        primary_execucao_id (int, optional): ID da execução considerada
            primária na comparação. Defaults to None.

    Returns:
        int: ID da comparação recém-criada (``comparacao_id``).
    """
    return await conn.fetchval(
        """
        INSERT INTO comparacoes
            (usuario_id, execucao_bounded_id, execucao_ortools_id, primary_execucao_id)
        VALUES ($1, $2, $3, $4) RETURNING comparacao_id
        """,
        usuario_id, exec_bounded_id, exec_ortools_id, primary_execucao_id,
    )


async def get_comparacao(conn, comparacao_id: int, usuario_id: int):
    """Busca uma comparação pelo ID, com métricas das execuções comparadas.

    Faz JOIN da comparação com as duas execuções (bounded e OR-Tools) para
    trazer, em uma única linha, status, task_id, valor objetivo, tempo de
    execução e número de iterações de cada solver. O filtro por ``usuario_id``
    garante que o usuário só acesse comparações próprias.

    Args:
        conn: Conexão asyncpg ativa usada para executar a query.
        comparacao_id (int): ID da comparação a consultar.
        usuario_id (int): ID do usuário dono da comparação.

    Returns:
        asyncpg.Record | None: Linha com os dados da comparação e métricas das
        execuções, ou None se a comparação não existir ou não pertencer ao
        usuário.
    """
    return await conn.fetchrow(
        """
        SELECT c.*,
               eb.status            AS status_b,
               eb.task_id           AS task_b,
               eb.valor_objetivo_lp AS obj_b,
               eb.tempo_execucao_ms AS tempo_b,
               eb.num_iteracoes     AS iter_b,
               et.status            AS status_o,
               et.task_id           AS task_o,
               et.valor_objetivo_lp AS obj_o,
               et.tempo_execucao_ms AS tempo_o,
               et.num_iteracoes     AS iter_o
          FROM comparacoes c
          JOIN execucoes eb ON eb.execucao_id = c.execucao_bounded_id
          JOIN execucoes et ON et.execucao_id = c.execucao_ortools_id
         WHERE c.comparacao_id = $1 AND c.usuario_id = $2
        """,
        comparacao_id, usuario_id,
    )


async def get_comparacao_by_execucao(conn, execucao_id: int, usuario_id: int):
    """Busca a comparação mais recente que envolve uma dada execução.

    Localiza a comparação em que a execução informada aparece como bounded,
    OR-Tools ou execução primária, trazendo também as métricas de ambas as
    execuções via JOIN. Quando há mais de uma, retorna a de maior
    ``comparacao_id`` (a mais recente). Filtra por ``usuario_id`` por
    segurança.

    Args:
        conn: Conexão asyncpg ativa usada para executar a query.
        execucao_id (int): ID da execução cujo registro de comparação se busca.
        usuario_id (int): ID do usuário dono da comparação.

    Returns:
        asyncpg.Record | None: Linha com os dados da comparação e métricas das
        execuções, ou None se nenhuma comparação envolver a execução para esse
        usuário.
    """
    return await conn.fetchrow(
        """
        SELECT c.*,
               eb.status            AS status_b,
               eb.task_id           AS task_b,
               eb.valor_objetivo_lp AS obj_b,
               eb.tempo_execucao_ms AS tempo_b,
               eb.num_iteracoes     AS iter_b,
               et.status            AS status_o,
               et.task_id           AS task_o,
               et.valor_objetivo_lp AS obj_o,
               et.tempo_execucao_ms AS tempo_o,
               et.num_iteracoes     AS iter_o
          FROM comparacoes c
          JOIN execucoes eb ON eb.execucao_id = c.execucao_bounded_id
          JOIN execucoes et ON et.execucao_id = c.execucao_ortools_id
         WHERE (c.execucao_bounded_id = $1 OR c.execucao_ortools_id = $1
                OR c.primary_execucao_id = $1)
           AND c.usuario_id = $2
         ORDER BY c.comparacao_id DESC
         LIMIT 1
        """,
        execucao_id, usuario_id,
    )


async def consolidate_comparacao(conn, comparacao_id: int,
                                  delta_obj: float, delta_tempo: int):
    """Consolida uma comparação marcando-a como concluída.

    Atualiza a comparação para o status ``'concluida'``, registra o timestamp
    de conclusão e grava os deltas calculados entre os dois solvers (diferença
    de valor objetivo e de tempo de execução).

    Args:
        conn: Conexão asyncpg ativa usada para executar a query.
        comparacao_id (int): ID da comparação a consolidar.
        delta_obj (float): Diferença de valor objetivo entre as execuções.
        delta_tempo (int): Diferença de tempo de execução em milissegundos.

    Returns:
        None: A função apenas executa o UPDATE, sem retornar dados.
    """
    await conn.execute(
        """
        UPDATE comparacoes SET
            status              = 'concluida',
            timestamp_concluido = NOW(),
            delta_objetivo      = $1,
            delta_tempo_ms      = $2
        WHERE comparacao_id = $3
        """,
        delta_obj, delta_tempo, comparacao_id,
    )
