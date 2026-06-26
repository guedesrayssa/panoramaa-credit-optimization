"""Router de consulta de usuários e seus dados associados.

Este módulo é responsável por:
- Retornar os dados do usuário autenticado (GET /users/me)
- Buscar usuário por e-mail ou por ID
  (GET /users/by-email/{email} e /users/{user_id})
- Retornar a execução mais recente de um usuário
  (GET /users/{user_id}/latest-execution)
- Retornar os resultados mais recentes de um usuário
  (GET /users/{user_id}/latest-results)

Todos os endpoints exigem usuário autenticado.
"""

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from ..core.database import get_connection
from ..dependencies.auth import get_current_user
from ..repositories.execution_repository import ExecutionRepository
from ..repositories.user_repository import UserRepository
from ..schemas.executions import ExecutionResponse
from ..schemas.results import ResultResponse
from ..schemas.users import UserResponse
from ..services.result_service import ResultService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
) -> dict:
    """Retorna os dados do usuário atualmente autenticado.

    Args:
        current_user (dict): Usuário autenticado resolvido pela dependência de auth.

    Returns:
        dict: Dados do usuário autenticado, compatível com UserResponse.
    """
    return current_user


@router.get("/by-email/{email}", response_model=UserResponse)
async def get_user_by_email(
    email: str,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Busca um usuário pelo endereço de e-mail.

    Args:
        email (str): E-mail do usuário a buscar.
        current_user (dict): Usuário autenticado (requerido para acesso).
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dados do usuário encontrado, compatível com UserResponse.

    Raises:
        HTTPException: 404 se nenhum usuário for encontrado com o e-mail informado.
    """
    user = await UserRepository(connection).get_by_email(email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")
    return user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Busca um usuário pelo seu identificador.

    Args:
        user_id (int): ID do usuário a buscar.
        current_user (dict): Usuário autenticado (requerido para acesso).
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dados do usuário encontrado, compatível com UserResponse.

    Raises:
        HTTPException: 404 se nenhum usuário for encontrado com o ID informado.
    """
    user = await UserRepository(connection).get(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")
    return user


@router.get("/{user_id}/latest-execution", response_model=ExecutionResponse)
async def get_latest_execution(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Retorna a execução mais recente de um usuário.

    Args:
        user_id (int): ID do usuário cuja última execução será buscada.
        current_user (dict): Usuário autenticado (requerido para acesso).
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dados da execução mais recente, compatível com ExecutionResponse.

    Raises:
        HTTPException: 404 se o usuário não possuir execuções.
    """
    execution = await ExecutionRepository(connection).get_latest_for_user(user_id)
    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução mais recente não encontrada.")
    return execution


@router.get("/{user_id}/latest-results", response_model=list[ResultResponse])
async def get_latest_results(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    """Retorna os resultados mais recentes de um usuário, paginados.

    Args:
        user_id (int): ID do usuário cujos resultados serão buscados.
        current_user (dict): Usuário autenticado (requerido para acesso).
        limit (int, optional): Número máximo de registros (1 a 1000). Defaults to 100.
        offset (int, optional): Deslocamento para paginação (>= 0). Defaults to 0.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        list[dict]: Lista de resultados mais recentes, compatível com list[ResultResponse].
    """
    return await ResultService(connection).latest_results(user_id, limit, offset)
