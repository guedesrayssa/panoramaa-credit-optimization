"""Router de dashboard de execuções.

Este módulo é responsável por:
- Listar os dashboards (resumos agregados) das execuções do usuário (GET /dashboard)
- Retornar o dashboard da execução mais recente do usuário (GET /dashboard/latest)
- Retornar o dashboard de uma execução específica
  (GET /dashboard/executions/{execution_id})

A lógica de agregação é delegada ao DashboardService; todos os endpoints são
escopados ao usuário autenticado.
"""

import asyncpg
from fastapi import APIRouter, Depends, Query

from ..core.database import get_connection
from ..dependencies.auth import get_current_user
from ..schemas.dashboard import DashboardResponse
from ..services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=list[DashboardResponse])
async def list_dashboard(
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    """Lista os dashboards das execuções do usuário autenticado, paginados.

    Args:
        current_user (dict): Usuário autenticado dono das execuções.
        limit (int, optional): Número máximo de registros (1 a 1000). Defaults to 100.
        offset (int, optional): Deslocamento para paginação (>= 0). Defaults to 0.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        list[dict]: Lista de dashboards, compatível com list[DashboardResponse].
    """
    return await DashboardService(connection).list_dashboard(current_user["usuario_id"], limit, offset)


@router.get("/latest", response_model=DashboardResponse)
async def latest_dashboard(
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Retorna o dashboard da execução mais recente do usuário autenticado.

    Args:
        current_user (dict): Usuário autenticado dono das execuções.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dashboard da execução mais recente, compatível com DashboardResponse.
    """
    return await DashboardService(connection).latest_dashboard(current_user["usuario_id"])


@router.get("/executions/{execution_id}", response_model=DashboardResponse)
async def execution_dashboard(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Retorna o dashboard de uma execução específica do usuário autenticado.

    Args:
        execution_id (int): ID da execução cujo dashboard será retornado.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dashboard da execução informada, compatível com DashboardResponse.
    """
    return await DashboardService(connection).get_execution_dashboard(execution_id, current_user["usuario_id"])
