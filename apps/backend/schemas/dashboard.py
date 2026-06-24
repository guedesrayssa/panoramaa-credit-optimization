from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class DashboardResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    execucao_id: int
    usuario_id: int
    timestamp_inicio: datetime
    valor_objetivo_lp: Decimal | None = None
    lucro_total_realizado: Decimal | None = None
    custo_pos_processamento: Decimal | None = None
    total_clientes: int
    total_aprovados: int
    total_rejeitados: int
    taxa_aprovacao_pct: Decimal | None = None
    exposicao_total: Decimal | None = None
    limite_medio: Decimal | None = None
    pd_media_carteira: Decimal | None = None
    solver: str | None = None
