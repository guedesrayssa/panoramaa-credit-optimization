from contextlib import asynccontextmanager

from fastapi import FastAPI

from apps.backend.core.config import get_settings
from apps.backend.core.db import close_db_pool, init_db_pool
from apps.backend.core.logging import setup_logging
from apps.backend.routers import health, optimize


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
        title="PANorama Backend",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.include_router(health.router)
    app.include_router(optimize.router, prefix=settings.api_prefix)

    return app


app = create_app()
