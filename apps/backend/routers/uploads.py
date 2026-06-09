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
