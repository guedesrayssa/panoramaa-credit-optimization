import asyncpg
from fastapi import APIRouter, Depends, Query

from ..core.database import get_connection
from ..dependencies.auth import get_current_user
from ..schemas.results import ResultResponse
from ..services.result_service import ResultService

router = APIRouter(prefix="/executions/{execution_id}", tags=["results"])


@router.get("/results", response_model=list[ResultResponse])
async def list_results(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    return await ResultService(connection).list_results(execution_id, current_user["usuario_id"], limit, offset)


@router.get("/results/{client_id}", response_model=ResultResponse)
async def get_result(
    execution_id: int,
    client_id: str,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    return await ResultService(connection).get_client_result(execution_id, current_user["usuario_id"], client_id)


@router.get("/approved-results", response_model=list[ResultResponse])
async def list_approved_results(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    return await ResultService(connection).list_results(execution_id, current_user["usuario_id"], limit, offset, aprovado=True)


@router.get("/rejected-results", response_model=list[ResultResponse])
async def list_rejected_results(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    return await ResultService(connection).list_results(execution_id, current_user["usuario_id"], limit, offset, aprovado=False)
