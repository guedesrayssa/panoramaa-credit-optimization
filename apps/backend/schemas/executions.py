from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


ExecutionStatus = Literal["em_fila", "em_execucao", "concluida", "falhou", "revogada"]


class ExecutionCreate(BaseModel):
    usuario_id: int
    parametros: dict[str, Any] = Field(default_factory=dict)
    base_origem: str | None = Field(default=None, max_length=255)
    base_hash: str | None = Field(default=None, max_length=64)


class ExecutionComplete(BaseModel):
    usuario_id: int


class ExecutionFail(BaseModel):
    usuario_id: int
    mensagem_erro: str = Field(min_length=1)


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    execucao_id: int
    usuario_id: int
    file_id: str | None = None
    timestamp_inicio: datetime | None = None
    timestamp_fim: datetime | None = None
    status: ExecutionStatus
    parametros: dict[str, Any]
    base_origem: str | None = None
    base_hash: str | None = None
    num_clientes_entrada: int | None = None
    num_clientes_elegiveis: int | None = None
    num_clientes_aprovados: int | None = None
    tempo_execucao_seg: Decimal | None = None
    valor_objetivo_lp: Decimal | None = None
    lucro_total_realizado: Decimal | None = None
    mensagem_erro: str | None = None


class ExecutionStatusResponse(BaseModel):
    execucao_id: int
    usuario_id: int
    status: ExecutionStatus
    mensagem_erro: str | None = None


class ExecucaoEnfileiradaResponse(BaseModel):
    execucao_id: int
    task_id: str
    status: ExecutionStatus
