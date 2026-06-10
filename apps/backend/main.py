from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.backend.core.config import get_settings
from apps.backend.core.db import close_db_pool, init_db_pool
from apps.backend.core.logging import setup_logging
from apps.backend.routers import auth, comparisons, dashboard, executions, exports, health, optimize, results, run as run_router, uploads, users


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if not settings.db_dsn:
            raise RuntimeError("DATABASE_URL nao configurado.")
        await init_db_pool(app, settings.db_dsn)
        try:
            yield
        finally:
            await close_db_pool(app)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://localhost:4173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(auth.router, prefix=settings.api_prefix)

    # Protected routes (require Bearer token)
    app.include_router(users.router, prefix=settings.api_prefix)
    app.include_router(optimize.router, prefix=settings.api_prefix)
    app.include_router(run_router.router, prefix=settings.api_prefix)
    app.include_router(executions.router, prefix=settings.api_prefix)
    app.include_router(results.router, prefix=settings.api_prefix)
    app.include_router(dashboard.router, prefix=settings.api_prefix)
    app.include_router(exports.router, prefix=settings.api_prefix)
    app.include_router(uploads.router, prefix=settings.api_prefix)
    app.include_router(
        comparisons.router,
        prefix="/api/v1/comparisons",
        tags=["comparisons"],
    )

    return app


app = create_app()

__all__ = ["app", "create_app"]
