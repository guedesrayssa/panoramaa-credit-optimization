import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status

from ..core.database import get_connection
from ..dependencies.auth import get_current_user
from ..repositories.execution_repository import ExecutionRepository
from ..schemas.executions import (
    ExecutionComplete,
    ExecutionCreate,
    ExecutionFail,
    ExecutionResponse,
    ExecutionStatusResponse,
    ExecucaoEnfileiradaResponse,
)
from ..services.execution_service import ExecutionService

router = APIRouter(prefix="/executions", tags=["executions"])


def get_pool_or_503(request: Request) -> asyncpg.Pool:
    pool: asyncpg.Pool | None = getattr(request.app.state, "db_pool", None)
    if pool is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Banco não configurado. Defina DATABASE_URL, POSTGRES_DSN ou SUPABASE_DB_URL.",
        )
    return pool


@router.post("", response_model=ExecucaoEnfileiradaResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_execution(
    payload: ExecutionCreate,
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> dict:
    payload.usuario_id = current_user["usuario_id"]
    service = ExecutionService(get_pool_or_503(request))
    return await service.create_and_run(payload)


@router.get("", response_model=list[ExecutionResponse])
async def list_executions(
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    return await ExecutionRepository(connection).list_by_user(current_user["usuario_id"], limit, offset)


@router.get("/{execution_id}", response_model=ExecutionResponse)
async def get_execution(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    execution = await ExecutionRepository(connection).get_for_user(execution_id, current_user["usuario_id"])
    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução não encontrada.")
    return execution


@router.get("/{execution_id}/status", response_model=ExecutionStatusResponse)
async def get_execution_status(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    execution = await ExecutionRepository(connection).get_for_user(execution_id, current_user["usuario_id"])
    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução não encontrada.")
    return {
        "execucao_id": execution["execucao_id"],
        "usuario_id": execution["usuario_id"],
        "status": execution["status"],
        "mensagem_erro": execution["mensagem_erro"],
    }


@router.post("/{execution_id}/complete", response_model=ExecutionResponse)
async def complete_execution(
    execution_id: int,
    payload: ExecutionComplete,
    request: Request,
    current_user: dict = Depends(get_current_user),
) -> dict:
    payload.usuario_id = current_user["usuario_id"]
    service = ExecutionService(get_pool_or_503(request))
    return await service.complete_existing(execution_id, payload.usuario_id)


@router.post("/{execution_id}/fail", response_model=ExecutionResponse)
async def fail_execution(
    execution_id: int,
    payload: ExecutionFail,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    payload.usuario_id = current_user["usuario_id"]
    execution = await ExecutionRepository(connection).fail(execution_id, payload.usuario_id, payload.mensagem_erro)
    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução não encontrada.")
    return execution


@router.delete("/{execution_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_execution(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> Response:
    repository = ExecutionRepository(connection)
    deleted = await repository.delete(execution_id, current_user["usuario_id"])
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução não encontrada.")
    await repository.refresh_dashboard()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
