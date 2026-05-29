from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

UploadStatus = Literal["pending", "uploaded", "validated", "rejected"]
UploadFormat = Literal["csv", "parquet"]


class UploadPresignRequest(BaseModel):
    usuario_id: int
    file_name: str = Field(min_length=1, max_length=255)
    content_type: str = Field(min_length=1, max_length=120)
    size_bytes: int = Field(gt=0)


class UploadPresignResponse(BaseModel):
    file_id: str
    upload_url: str
    storage_bucket: str
    storage_key: str
    expires_in: int


class UploadConfirmRequest(BaseModel):
    usuario_id: int
    file_id: str


class UploadResponse(BaseModel):
    file_id: str
    usuario_id: int
    status: UploadStatus
    file_name: str
    content_type: str | None = None
    size_bytes: int | None = None
    storage_bucket: str
    storage_key: str
    file_format: UploadFormat | None = None
    validation_error: str | None = None
    created_at: datetime
    updated_at: datetime
