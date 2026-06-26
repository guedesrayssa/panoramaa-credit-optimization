"""Router de execuções de otimização.

Este módulo é responsável por:
- Criar e enfileirar novas execuções (POST /executions)
- Listar as execuções do usuário (GET /executions)
- Consultar uma execução e seu status (GET /executions/{id} e /{id}/status)
- Marcar execuções como concluídas ou falhas
  (POST /executions/{id}/complete e /{id}/fail)
- Remover execuções e atualizar o dashboard (DELETE /executions/{id})

Todos os endpoints são escopados ao usuário autenticado.
"""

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
    """Obtém o pool de conexões da aplicação ou falha com 503.

    Args:
        request (Request): Requisição usada para acessar app.state.db_pool.

    Returns:
        asyncpg.Pool: Pool de conexões configurado na aplicação.

    Raises:
        HTTPException: 503 (SERVICE_UNAVAILABLE) se o banco não estiver configurado.
    """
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
    """Cria uma execução e a enfileira para processamento.

    Associa a execução ao usuário autenticado e delega ao ExecutionService a
    criação e o enfileiramento da tarefa de otimização.

    Args:
        payload (ExecutionCreate): Parâmetros, base de origem e hash da execução.
        request (Request): Requisição usada para obter o pool de conexões.
        current_user (dict): Usuário autenticado; sobrescreve payload.usuario_id.

    Returns:
        dict: Dados da execução enfileirada, compatível com ExecucaoEnfileiradaResponse.

    Raises:
        HTTPException: 503 se o banco não estiver configurado.
    """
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
    """Lista as execuções do usuário autenticado, paginadas.

    Args:
        current_user (dict): Usuário autenticado dono das execuções.
        limit (int, optional): Número máximo de registros (1 a 1000). Defaults to 100.
        offset (int, optional): Deslocamento para paginação (>= 0). Defaults to 0.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        list[dict]: Lista de execuções, compatível com list[ExecutionResponse].
    """
    return await ExecutionRepository(connection).list_by_user(current_user["usuario_id"], limit, offset)


@router.get("/{execution_id}", response_model=ExecutionResponse)
async def get_execution(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> dict:
    """Retorna os dados completos de uma execução do usuário autenticado.

    Args:
        execution_id (int): ID da execução a consultar.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dados da execução, compatível com ExecutionResponse.

    Raises:
        HTTPException: 404 se a execução não for encontrada para o usuário.
    """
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
    """Retorna o status resumido de uma execução do usuário autenticado.

    Args:
        execution_id (int): ID da execução a consultar.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Subconjunto de campos (execucao_id, usuario_id, status, mensagem_erro),
            compatível com ExecutionStatusResponse.

    Raises:
        HTTPException: 404 se a execução não for encontrada para o usuário.
    """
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
    """Marca uma execução existente como concluída.

    Associa a operação ao usuário autenticado e delega ao ExecutionService a
    finalização da execução.

    Args:
        execution_id (int): ID da execução a concluir.
        payload (ExecutionComplete): Dados de conclusão; usuario_id é sobrescrito.
        request (Request): Requisição usada para obter o pool de conexões.
        current_user (dict): Usuário autenticado dono da execução.

    Returns:
        dict: Dados atualizados da execução, compatível com ExecutionResponse.

    Raises:
        HTTPException: 503 se o banco não estiver configurado.
    """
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
    """Marca uma execução como falha, registrando a mensagem de erro.

    Args:
        execution_id (int): ID da execução a marcar como falha.
        payload (ExecutionFail): Mensagem de erro; usuario_id é sobrescrito.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        dict: Dados atualizados da execução, compatível com ExecutionResponse.

    Raises:
        HTTPException: 404 se a execução não for encontrada para o usuário.
    """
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
    """Remove uma execução do usuário e atualiza o dashboard.

    Após a remoção bem-sucedida, recalcula a view de dashboard para refletir a
    exclusão.

    Args:
        execution_id (int): ID da execução a remover.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        Response: Resposta vazia com status 204 (NO_CONTENT) em caso de sucesso.

    Raises:
        HTTPException: 404 se a execução não for encontrada para o usuário.
    """
    repository = ExecutionRepository(connection)
    deleted = await repository.delete(execution_id, current_user["usuario_id"])
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução não encontrada.")
    await repository.refresh_dashboard()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
