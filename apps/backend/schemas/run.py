from typing import Any, Literal

from pydantic import BaseModel, Field


class RunStartRequest(BaseModel):
    usuario_id: int
    dataset: Literal["mock", "file"]
    solver: Literal["bounded_simplex", "or_tools"] = "bounded_simplex"
    parametros: dict[str, Any] = Field(default_factory=dict)
    base_origem: str | None = Field(default=None, max_length=255)
    base_hash: str | None = Field(default=None, max_length=64)

    file_name: str | None = Field(default=None, max_length=255)
    content_type: str | None = Field(default=None, max_length=120)
    size_bytes: int | None = Field(default=None, gt=0)


class RunStatusResponse(BaseModel):
    run_id: str | None = None
    execucao_id: int | None = None
    status: str
    presigned_url: str | None = None
    storage_bucket: str | None = None
    storage_key: str | None = None
    expires_in: int | None = None


class RunConfirmRequest(BaseModel):
    usuario_id: int
    run_id: str
    parametros: dict[str, Any] = Field(default_factory=dict)
    base_origem: str | None = Field(default=None, max_length=255)
    base_hash: str | None = Field(default=None, max_length=64)
