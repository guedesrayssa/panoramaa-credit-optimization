import json

import asyncpg
from fastapi import HTTPException, Request, status

from apps.backend.core.config import get_settings


async def create_pool() -> asyncpg.Pool | None:
    dsn = get_settings().db_dsn
    if not dsn:
        return None

    async def init_connection(connection: asyncpg.Connection) -> None:
        # Mantém JSONB como dict/list no Python, evitando conversões manuais em cada query.
        await connection.set_type_codec(
            "jsonb",
            encoder=json.dumps,
            decoder=json.loads,
            schema="pg_catalog",
        )

    return await asyncpg.create_pool(dsn=dsn, min_size=1, max_size=10, init=init_connection)


async def get_connection(request: Request) -> asyncpg.Connection:
    pool: asyncpg.Pool | None = getattr(request.app.state, "db_pool", None)
    if pool is None:
        # O healthcheck pode subir sem banco; as rotas de dados falham explicitamente.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Banco não configurado. Defina DATABASE_URL, POSTGRES_DSN ou SUPABASE_DB_URL.",
        )
    async with pool.acquire() as connection:
        yield connection
