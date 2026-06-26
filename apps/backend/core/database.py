"""Módulo de gerenciamento de conexões com banco de dados.

Configura pool de conexões assíncronas com asyncpg e provide dependéncias
para inÉtores FastAPI.

Exemplo de uso:
    >>> from fastapi import Depends
    >>> from database import get_connection
    >>> async def minha_rota(conn = Depends(get_connection)):
    ...     resultado = await conn.fetch('SELECT * FROM tabela')
"""

import json

import asyncpg
from fastapi import HTTPException, Request, status

from apps.backend.core.config import get_settings


async def create_pool() -> asyncpg.Pool | None:
    """Cria pool de conexões assíncronas com banco de dados.

    Configura codec JSON para mapear JSONB automaticamente para dict/list no Python.
    Retorna None se DATABASE_URL não está configurada.

    Returns:
        asyncpg.Pool | None: Pool de conexões ou None se DB não configurada.

    Note:
        Pool tem min_size=1 e max_size=10 de conexões.
        Codec JSON evita conversões manuais em cada query.
    """
    dsn = get_settings().db_dsn
    if not dsn:
        return None

    async def init_connection(connection: asyncpg.Connection) -> None:
        """Inicializa cada nova conexão do pool com o codec JSONB.

        Registra um codec que mantém valores JSONB como dict/list no Python,
        evitando conversões manuais em cada query.

        Args:
            connection (asyncpg.Connection): Conexão recém-criada do pool.
        """
        # Mantém JSONB como dict/list no Python, evitando conversões manuais em cada query.
        await connection.set_type_codec(
            "jsonb",
            encoder=json.dumps,
            decoder=json.loads,
            schema="pg_catalog",
        )

    return await asyncpg.create_pool(dsn=dsn, min_size=1, max_size=10, init=init_connection)


async def get_connection(request: Request) -> asyncpg.Connection:
    """Dependency injetor FastAPI que adquire conexão do pool.

    Retorna uma conexão do pool para ser usada em rota e a libera automaticamente
    após a rota terminar.

    Args:
        request (Request): Requisição FastAPI (usado para acessar pool em app.state).

    Yields:
        asyncpg.Connection: Conexão adquirida do pool.

    Raises:
        HTTPException: Status 503 se pool não está configurado.

    Note:
        Usar como dependência em funções de rota: async def rota(conn = Depends(get_connection))
    """
    pool: asyncpg.Pool | None = getattr(request.app.state, "db_pool", None)
    if pool is None:
        # O healthcheck pode subir sem banco; as rotas de dados falham explicitamente.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Banco não configurado. Defina DATABASE_URL, POSTGRES_DSN ou SUPABASE_DB_URL.",
        )
    async with pool.acquire() as connection:
        yield connection
