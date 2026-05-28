import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from ..core.database import get_connection
from ..repositories.execution_repository import ExecutionRepository
from ..repositories.user_repository import UserRepository
from ..schemas.executions import ExecutionResponse
from ..schemas.results import ResultResponse
from ..schemas.users import UserCreate, UserResponse
from ..services.result_service import ResultService

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    response: Response,
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    try:
        return await UserRepository(connection).create(payload.nome, payload.email)
    except asyncpg.UniqueViolationError as exc:
        existing = await UserRepository(connection).get_by_email(payload.email)
        if not existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="E-mail já cadastrado.") from exc
        response.status_code = status.HTTP_200_OK
        return existing


@router.get("/by-email/{email}", response_model=UserResponse)
async def get_user_by_email(email: str, connection: asyncpg.Connection = Depends(get_connection)) -> dict:
    user = await UserRepository(connection).get_by_email(email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")
    return user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, connection: asyncpg.Connection = Depends(get_connection)) -> dict:
    user = await UserRepository(connection).get(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")
    return user


@router.get("/{user_id}/latest-execution", response_model=ExecutionResponse)
async def get_latest_execution(user_id: int, connection: asyncpg.Connection = Depends(get_connection)) -> dict:
    execution = await ExecutionRepository(connection).get_latest_for_user(user_id)
    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução mais recente não encontrada.")
    return execution


@router.get("/{user_id}/latest-results", response_model=list[ResultResponse])
async def get_latest_results(
    user_id: int,
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    return await ResultService(connection).latest_results(user_id, limit, offset)
