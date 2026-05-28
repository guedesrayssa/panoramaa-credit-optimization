from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    execucao_id: int
    cliente_id: str
    pd_original: Decimal
    pd_recalibrada: Decimal
    faixa_pd: str | None = None
    alpha: Decimal
    lgd: Decimal | None = None
    retorno_esperado: Decimal | None = None
    pi_unit: Decimal | None = None
    p: Decimal | None = None
    l_otimo_lp: Decimal | None = None
    l_final: Decimal | None = None
    lucro_lp: Decimal | None = None
    lucro_realizado: Decimal | None = None
    elegivel: bool
    aprovado: bool
    motivo_rejeicao: str | None = None
