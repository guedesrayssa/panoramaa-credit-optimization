"""Módulo auxiliar de gerenciamento de banco de dados.

Provide funções para inicializar e fechar pool de conexões, além de
fornecer conexão como dependência de rota.

Note:
    Este módulo pode estar deprecated em favor de database.py.
"""

import json

import asyncpg
from fastapi import Request


def create_pool(database_url: str) -> asyncpg.Pool:
    """Cria pool de conexões assíncronas.

    Configura codec JSON para JSONB automaticamente.

    Args:
        database_url (str): URL de conexão PostgreSQL (DSN).

    Returns:
        asyncpg.Pool: Pool configurado mas não inicializado.

    Note:
        Retorna Pool não inicializado. Chamar await pool para inicializar.
    """
    async def init_connection(connection: asyncpg.Connection) -> None:
        """Inicializa cada nova conexão do pool com o codec JSONB.

        Registra um codec que mantém valores JSONB como dict/list no Python,
        evitando conversões manuais em cada query.

        Args:
            connection (asyncpg.Connection): Conexão recém-criada do pool.
        """
        await connection.set_type_codec(
            "jsonb",
            encoder=json.dumps,
            decoder=json.loads,
            schema="pg_catalog",
        )

    return asyncpg.create_pool(dsn=database_url, min_size=1, max_size=10, init=init_connection)


async def init_db_pool(app, database_url: str) -> None:
    """Inicializa pool de conexões e armazena em app.state.

    Args:
        app: Aplicação FastAPI.
        database_url (str): URL de conexão PostgreSQL.
    """
    app.state.db_pool = await create_pool(database_url)


async def close_db_pool(app) -> None:
    """Fecha pool de conexões.

    Args:
        app: Aplicação FastAPI.
    """
    pool = getattr(app.state, "db_pool", None)
    if pool:
        await pool.close()


async def get_db_conn(request: Request):
    """Dependency injetor que fornece conexão do pool.

    Args:
        request (Request): Requisição FastAPI.

    Yields:
        asyncpg.Connection: Conexão do pool.
    """
    pool = request.app.state.db_pool
    async with pool.acquire() as conn:
        yield conn
