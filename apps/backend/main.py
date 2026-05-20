from fastapi import FastAPI

from apps.backend.core.config import get_settings
from apps.backend.core.logging import setup_logging
from apps.backend.routers import health, optimize


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(settings.log_level)

    app = FastAPI(
        title="PANorama Backend",
        version="0.1.0",
    )

    app.include_router(health.router)
    app.include_router(optimize.router, prefix=settings.api_prefix)

    return app


app = create_app()
