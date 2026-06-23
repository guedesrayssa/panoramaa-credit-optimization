"""Módulo de inicialização da aplicação FastAPI.

Este módulo é responsável por:
- Criar e configurar a instância da aplicação FastAPI (PANORAMA API)
- Configurar middleware de CORS para os frontends conhecidos
- Registrar os routers públicos e protegidos sob o prefixo da API
- Gerenciar o ciclo de vida do pool de conexões com o banco de dados

Exemplo de uso:
    >>> from apps.backend.main import create_app
    >>> app = create_app()
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.backend.core.config import get_settings
from apps.backend.core.db import close_db_pool, init_db_pool
from apps.backend.core.logging import setup_logging
from apps.backend.routers import auth, comparisons, dashboard, executions, exports, health, optimize, results, run as run_router, uploads, users


def create_app() -> FastAPI:
    """Cria e configura a instância da aplicação FastAPI.

    Carrega as configurações, inicializa o logging, monta o middleware de CORS,
    registra os routers públicos e protegidos e associa o gerenciador de ciclo
    de vida responsável pelo pool de conexões.

    Returns:
        FastAPI: Aplicação FastAPI pronta para ser servida.
    """
    settings = get_settings()
    setup_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """Gerencia o ciclo de vida do pool de conexões da aplicação.

        Inicializa o pool de conexões com o banco no startup e o fecha de forma
        garantida no shutdown, mesmo em caso de erro durante a execução.

        Args:
            app (FastAPI): Aplicação cujo estado armazenará o pool de conexões.

        Yields:
            None: Cede o controle enquanto a aplicação está em execução.

        Raises:
            RuntimeError: Se a variável DATABASE_URL não estiver configurada.
        """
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
