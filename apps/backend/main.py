from contextlib import asynccontextmanager

from fastapi import FastAPI

from apps.backend.core.config import get_settings
from apps.backend.core.database import create_pool
from apps.backend.core.logging import setup_logging
from apps.backend.routers import dashboard, executions, exports, health, optimize, results, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db_pool = await create_pool()
    try:
        yield
    finally:
        pool = getattr(app.state, "db_pool", None)
        if pool is not None:
            await pool.close()


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if not settings.database_url:
            raise RuntimeError("DATABASE_URL nao configurado.")
        await init_db_pool(app, settings.database_url)
        try:
            yield
        finally:
            await close_db_pool(app)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.include_router(health.router)
    app.include_router(optimize.router, prefix=settings.api_prefix)
    app.include_router(users.router, prefix=settings.api_prefix)
    app.include_router(executions.router, prefix=settings.api_prefix)
    app.include_router(results.router, prefix=settings.api_prefix)
    app.include_router(dashboard.router, prefix=settings.api_prefix)
    app.include_router(exports.router, prefix=settings.api_prefix)

    return app


app = create_app()

__all__ = ["app", "create_app"]
