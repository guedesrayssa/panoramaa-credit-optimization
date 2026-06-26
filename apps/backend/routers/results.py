"""Router de resultados por cliente de uma execução.

Este módulo é responsável por:
- Listar todos os resultados de uma execução (GET .../results)
- Consultar o resultado de um cliente específico (GET .../results/{client_id})
- Listar apenas os resultados aprovados (GET .../approved-results)
- Listar apenas os resultados rejeitados (GET .../rejected-results)

A lógica de consulta e filtragem é delegada ao ResultService; todos os
endpoints são escopados ao usuário autenticado.
"""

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
    """Lista os resultados de uma execução do usuário autenticado, paginados.

    Args:
        execution_id (int): ID da execução cujos resultados serão listados.
        current_user (dict): Usuário autenticado dono da execução.
        limit (int, optional): Número máximo de registros (1 a 1000). Defaults to 100.
        offset (int, optional): Deslocamento para paginação (>= 0). Defaults to 0.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        list[dict]: Lista de resultados, compatível com list[ResultResponse].
    """
    return await ResultService(connection).list_results(execution_id, current_user["usuario_id"], limit, offset)


@router.get("/results/{client_id}", response_model=ResultResponse)
async def get_result(
    execution_id: int,
    client_id: str,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Retorna o resultado de um cliente específico dentro de uma execução.

    Args:
        execution_id (int): ID da execução à qual o resultado pertence.
        client_id (str): Identificador do cliente cujo resultado será consultado.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Resultado do cliente, compatível com ResultResponse.
    """
    return await ResultService(connection).get_client_result(execution_id, current_user["usuario_id"], client_id)


@router.get("/approved-results", response_model=list[ResultResponse])
async def list_approved_results(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    """Lista apenas os resultados aprovados de uma execução, paginados.

    Args:
        execution_id (int): ID da execução cujos resultados serão listados.
        current_user (dict): Usuário autenticado dono da execução.
        limit (int, optional): Número máximo de registros (1 a 1000). Defaults to 100.
        offset (int, optional): Deslocamento para paginação (>= 0). Defaults to 0.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        list[dict]: Lista de resultados aprovados, compatível com list[ResultResponse].
    """
    return await ResultService(connection).list_results(execution_id, current_user["usuario_id"], limit, offset, aprovado=True)


@router.get("/rejected-results", response_model=list[ResultResponse])
async def list_rejected_results(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    connection: asyncpg.Connection = Depends(get_connection),
) -> list[dict]:
    """Lista apenas os resultados rejeitados de uma execução, paginados.

    Args:
        execution_id (int): ID da execução cujos resultados serão listados.
        current_user (dict): Usuário autenticado dono da execução.
        limit (int, optional): Número máximo de registros (1 a 1000). Defaults to 100.
        offset (int, optional): Deslocamento para paginação (>= 0). Defaults to 0.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        list[dict]: Lista de resultados rejeitados, compatível com list[ResultResponse].
    """
    return await ResultService(connection).list_results(execution_id, current_user["usuario_id"], limit, offset, aprovado=False)
