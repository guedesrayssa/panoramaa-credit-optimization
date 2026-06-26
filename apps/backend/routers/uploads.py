"""Router de upload de arquivos em duas etapas (presign + confirm).

Este módulo é responsável por:
- Gerar uma URL presignada para upload de arquivo (POST /uploads/presign)
- Confirmar e validar um upload concluído (POST /uploads/confirm)

A lógica de geração de URLs e validação é delegada ao UploadsService; todos os
endpoints são escopados ao usuário autenticado.
"""

import asyncpg
from fastapi import APIRouter, Depends

from apps.backend.core.config import Settings, get_settings
from apps.backend.core.db import get_db_conn
from apps.backend.dependencies.auth import get_current_user
from apps.backend.repositories.uploads_repository import UploadsRepository
from apps.backend.schemas.uploads import (
    UploadConfirmRequest,
    UploadPresignRequest,
    UploadPresignResponse,
    UploadResponse,
)
from apps.backend.services.uploads_service import UploadsService

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("/presign", response_model=UploadPresignResponse, status_code=201)
async def presign_upload(
    payload: UploadPresignRequest,
    current_user: dict = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
    conn: asyncpg.Connection = Depends(get_db_conn),
) -> UploadPresignResponse:
    """Gera uma URL presignada para upload de arquivo do usuário autenticado.

    Args:
        payload (UploadPresignRequest): Metadados do arquivo (nome, content_type,
            tamanho); usuario_id é sobrescrito com o do usuário autenticado.
        current_user (dict): Usuário autenticado dono do upload.
        settings (Settings): Configurações da aplicação injetadas via Depends.
        conn (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        UploadPresignResponse: URL presignada e dados de storage para o envio do arquivo.
    """
    payload.usuario_id = current_user["usuario_id"]
    service = UploadsService(settings, UploadsRepository(conn))
    return UploadPresignResponse(**(await service.create_presign(**payload.model_dump())))


@router.post("/confirm", response_model=UploadResponse)
async def confirm_upload(
    payload: UploadConfirmRequest,
    current_user: dict = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
    conn: asyncpg.Connection = Depends(get_db_conn),
) -> UploadResponse:
    """Confirma e valida um upload concluído pelo usuário autenticado.

    Verifica que o arquivo foi enviado ao storage, valida seu conteúdo/formato
    e atualiza o registro do upload, retornando seus metadados.

    Args:
        payload (UploadConfirmRequest): Identificador do upload (file_id);
            usuario_id é sobrescrito com o do usuário autenticado.
        current_user (dict): Usuário autenticado dono do upload.
        settings (Settings): Configurações da aplicação injetadas via Depends.
        conn (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        UploadResponse: Metadados do upload confirmado (status, formato, storage,
            eventual erro de validação e timestamps).
    """
    payload.usuario_id = current_user["usuario_id"]
    service = UploadsService(settings, UploadsRepository(conn))
    upload = await service.confirm_and_validate(payload.usuario_id, payload.file_id)
    return UploadResponse(
        file_id=str(upload["file_id"]),
        usuario_id=upload["usuario_id"],
        status=upload["status"],
        file_name=upload["original_filename"],
        content_type=upload["content_type"],
        size_bytes=upload["size_bytes"],
        storage_bucket=upload["storage_bucket"],
        storage_key=upload["storage_key"],
        file_format=upload["file_format"],
        validation_error=upload["validation_error"],
        created_at=upload["created_at"],
        updated_at=upload["updated_at"],
    )
