import asyncpg
from fastapi import APIRouter, Depends, Query

from ..core.database import get_connection
from ..schemas.dashboard import DashboardResponse
from ..services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=list[DashboardResponse])
async def list_dashboard(
    usuario_id: int,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    return await DashboardService(connection).list_dashboard(usuario_id, limit, offset)


@router.get("/latest", response_model=DashboardResponse)
async def latest_dashboard(
    usuario_id: int,
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    return await DashboardService(connection).latest_dashboard(usuario_id)


@router.get("/executions/{execution_id}", response_model=DashboardResponse)
async def execution_dashboard(
    execution_id: int,
    usuario_id: int,
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    return await DashboardService(connection).get_execution_dashboard(execution_id, usuario_id)
