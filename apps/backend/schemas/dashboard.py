"""Módulo de schemas Pydantic para o dashboard de resultados.

Este módulo é responsável por:
- Definir o modelo agregado de indicadores de uma execução

O modelo aqui definido é usado como response do recurso de dashboard,
consolidando métricas resumidas (financeiras e de carteira) de uma execução
de otimização.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class DashboardResponse(BaseModel):
    """Indicadores agregados de uma execução para o dashboard.

    Modelo de response que consolida métricas financeiras e estatísticas da
    carteira de clientes resultante de uma execução de otimização.

    Attributes:
        execucao_id (int): Identificador da execução.
        usuario_id (int): Identificador do usuário dono da execução.
        timestamp_inicio (datetime): Momento de início da execução.
        valor_objetivo_lp (Decimal | None): Valor da função objetivo do LP.
        lucro_total_realizado (Decimal | None): Lucro total realizado.
        custo_pos_processamento (Decimal | None): Custo de pós-processamento.
        total_clientes (int): Total de clientes considerados.
        total_aprovados (int): Total de clientes aprovados.
        total_rejeitados (int): Total de clientes rejeitados.
        taxa_aprovacao_pct (Decimal | None): Taxa de aprovação em percentual.
        exposicao_total (Decimal | None): Exposição total da carteira.
        limite_medio (Decimal | None): Limite médio concedido.
        pd_media_carteira (Decimal | None): PD média da carteira.
    """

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
