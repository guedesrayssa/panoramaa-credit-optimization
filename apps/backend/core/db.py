import asyncpg
from fastapi import Request


def create_pool(database_url: str) -> asyncpg.Pool:
    return asyncpg.create_pool(dsn=database_url)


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
