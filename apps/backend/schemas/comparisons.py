from typing import Optional

from pydantic import BaseModel


class ComparacaoCreate(BaseModel):
    usuario_id:           int
    parametros:           dict = {}
    base_origem:          Optional[str] = None
    base_hash:            Optional[str] = None
    file_id:              Optional[str] = None
    primary_execucao_id:  Optional[int] = None


class SolverInfo(BaseModel):
    execucao_id:       int
    task_id:           str
    status:            str
    solver:            str
    valor_objetivo:    Optional[float] = None
    tempo_execucao_ms: Optional[int]   = None
    num_iteracoes:     Optional[int]   = None


class ComparacaoResponse(BaseModel):
    comparacao_id:   int
    status:          str
    bounded_simplex: Optional[SolverInfo] = None
    or_tools:        Optional[SolverInfo] = None
    delta_objetivo:  Optional[float]      = None
    delta_tempo_ms:  Optional[int]        = None
