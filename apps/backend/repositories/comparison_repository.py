async def insert_comparacao(conn, usuario_id: int,
                             exec_bounded_id: int,
                             exec_ortools_id: int,
                             primary_execucao_id: int = None) -> int:
    return await conn.fetchval(
        """
        INSERT INTO comparacoes
            (usuario_id, execucao_bounded_id, execucao_ortools_id, primary_execucao_id)
        VALUES ($1, $2, $3, $4) RETURNING comparacao_id
        """,
        usuario_id, exec_bounded_id, exec_ortools_id, primary_execucao_id,
    )


async def get_comparacao(conn, comparacao_id: int, usuario_id: int):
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
