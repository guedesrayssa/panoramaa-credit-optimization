import asyncio
import os
import uuid

from fastapi import HTTPException, status

from apps.backend.core.config import Settings
from apps.backend.core.storage import create_s3_client, generate_presigned_put_url
from apps.backend.repositories.uploads_repository import UploadsRepository


class UploadsService:
    def __init__(self, settings: Settings, repo: UploadsRepository):
        self.settings = settings
        self.repo = repo

    async def create_presign(
        self,
        usuario_id: int,
        file_name: str,
        content_type: str,
        size_bytes: int,
    ) -> dict:
        self._ensure_storage_config()
        try:
            self._validate_size(size_bytes)
        except HTTPException as exc:
            await self.repo.mark_rejected(file_id, exc.detail)
            raise
        file_ext = self._extract_ext(file_name)
        self._validate_extension(file_ext)

        file_id = str(uuid.uuid4())
        storage_key = f"uploads/{usuario_id}/{file_id}.{file_ext}"
        storage_bucket = self._get_bucket()

        await self.repo.create_pending(
            file_id=file_id,
            usuario_id=usuario_id,
            file_name=file_name,
            content_type=content_type,
            size_bytes=size_bytes,
            storage_bucket=storage_bucket,
            storage_key=storage_key,
        )

        upload_url = await asyncio.to_thread(
            generate_presigned_put_url,
            self.settings,
            storage_bucket,
            storage_key,
            content_type,
        )
        return {
            "file_id": file_id,
            "upload_url": upload_url,
            "storage_bucket": storage_bucket,
            "storage_key": storage_key,
            "expires_in": self.settings.presign_expiration_seconds,
        }

    async def confirm_and_validate(self, usuario_id: int, file_id: str) -> dict:
        upload = await self.repo.get_for_user(file_id, usuario_id)
        if not upload:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Upload nao encontrado.")

        self._ensure_storage_config()

        client = create_s3_client(self.settings)

        head = await asyncio.to_thread(
            client.head_object,
            Bucket=upload["storage_bucket"],
            Key=upload["storage_key"],
        )
        size_bytes = head.get("ContentLength")
        content_type = head.get("ContentType")

        self._validate_size(size_bytes)
        await self.repo.mark_uploaded(file_id, content_type, size_bytes)

        sample = await asyncio.to_thread(
            _read_object_prefix,
            client,
            upload["storage_bucket"],
            upload["storage_key"],
            4096,
        )

        detected_format = _detect_format(sample)
        allowed = {ext.lower() for ext in self.settings.upload_allowed_types}
        if detected_format not in allowed:
            rejected = await self.repo.mark_rejected(
                file_id,
                "Formato invalido. Apenas CSV ou Parquet sao aceitos.",
            )
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=rejected["validation_error"])

        validated = await self.repo.mark_validated(file_id, detected_format)
        return validated

    def _validate_size(self, size_bytes: int | None) -> None:
        if size_bytes is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tamanho do arquivo nao informado.")
        max_bytes = self.settings.upload_max_mb * 1024 * 1024
        if size_bytes > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Arquivo excede {self.settings.upload_max_mb} MB.",
            )

    def _validate_extension(self, ext: str) -> None:
        allowed = {ext.lower() for ext in self.settings.upload_allowed_types}
        if ext not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Extensao invalida. Apenas CSV ou Parquet sao aceitos.",
            )

    def _extract_ext(self, file_name: str) -> str:
        return os.path.splitext(file_name)[1].lower().lstrip(".")

    def _get_bucket(self) -> str:
        if not self.settings.storage_bucket:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="STORAGE_BUCKET nao configurado.",
            )
        return self.settings.storage_bucket

    def _ensure_storage_config(self) -> None:
        if not self.settings.storage_access_key or not self.settings.storage_secret_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Credenciais do storage nao configuradas.",
            )
        if not self.settings.storage_endpoint_url:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="STORAGE_ENDPOINT_URL nao configurado.",
            )


def _read_object_prefix(client, bucket: str, key: str, size: int) -> bytes:
    obj = client.get_object(Bucket=bucket, Key=key, Range=f"bytes=0-{size - 1}")
    return obj["Body"].read()


def _detect_format(sample: bytes) -> str:
    if sample.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if sample.startswith(b"PAR1"):
        return "parquet"

    text = sample.decode("utf-8", errors="ignore")
    if not text:
        return "unknown"

    printable = sum(1 for ch in text if ch.isprintable())
    if printable / max(len(text), 1) < 0.9:
        return "unknown"

    if "," in text or ";" in text or "\n" in text:
        return "csv"

    return "unknown"
