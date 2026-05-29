from typing import Literal

from pydantic import BaseModel, Field, model_validator


class OptimizeRequest(BaseModel):
    usuario_id: int = 1
    dataset: Literal["mock", "file"] = "mock"
    file_id: str | None = None
    limit: int | None = None
    pd_ref: float = Field(..., gt=0, le=1, description="Teto de inadimplência física (PD média).")
    pd_fin_ref: float = Field(..., gt=0, le=1, description="Teto de inadimplência financeira ponderada por PD.")
    lgd: float = Field(..., gt=0, le=1, description="Loss given default (0-1).")
    # Aceitos por compatibilidade com a UI; ainda não há restrição correspondente no LP.
    min_clientes: int | None = None
    min_volume: float | None = None

    @model_validator(mode="after")
    def _validate_file_id(self):
        if self.dataset == "file" and not self.file_id:
            raise ValueError("file_id e obrigatorio quando dataset='file'.")
        return self


class OptimizeDefaults(BaseModel):
    r: float
    u: float
    lgd: float
    T: int
    l_min: float
    l_max: float
    pd_ref: float
    pd_fin_ref: float


class ClientResult(BaseModel):
    token: str
    PD: float
    p: float
    C: float
    pi_unit: float
    L_star: float
    status: Literal["ACEITO", "RECUSADO"]
    motivo: str


class OptimizeSummary(BaseModel):
    status: Literal["APROVADA", "REPROVADA"]
    total_clientes: int
    aprovados: int
    recusados: int
    pd_media: float
    valor_objetivo: float


class OptimizeResponse(BaseModel):
    summary: OptimizeSummary
    clients: list[ClientResult]


class OptimizeEnqueueResponse(BaseModel):
    task_id: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    result: dict | None = None
    error: str | None = None


class TaskRevokeResponse(BaseModel):
    task_id: str
    revoked: bool


class QueueControlResponse(BaseModel):
    queue: str
    action: Literal["pause", "resume"]
    detail: dict | list | None = None
