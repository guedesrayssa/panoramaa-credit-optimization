import json

import asyncpg
from fastapi import Request


def create_pool(database_url: str) -> asyncpg.Pool:
    async def init_connection(connection: asyncpg.Connection) -> None:
        await connection.set_type_codec(
            "jsonb",
            encoder=json.dumps,
            decoder=json.loads,
            schema="pg_catalog",
        )

    return asyncpg.create_pool(dsn=database_url, min_size=1, max_size=10, init=init_connection)


async def init_db_pool(app, database_url: str) -> None:
    app.state.db_pool = await create_pool(database_url)


async def close_db_pool(app) -> None:
    pool = getattr(app.state, "db_pool", None)
    if pool:
        await pool.close()


async def get_db_conn(request: Request):
    pool = request.app.state.db_pool
    async with pool.acquire() as conn:
        yield conn
