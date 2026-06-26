"""Módulo de schemas Pydantic para resultados por cliente.

Este módulo é responsável por:
- Definir o modelo de resultado detalhado de um cliente em uma execução

O modelo aqui definido é usado como response do recurso de resultados,
expondo, por cliente, os valores calculados pela otimização (PD, limites,
lucros e decisão de aprovação).
"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ResultResponse(BaseModel):
    """Resultado detalhado da otimização para um cliente.

    Modelo de response que descreve os valores calculados e a decisão de
    crédito de um cliente específico dentro de uma execução.

    Attributes:
        execucao_id (int): Identificador da execução.
        cliente_id (str): Identificador do cliente.
        pd_original (Decimal): PD original informada para o cliente.
        pd_recalibrada (Decimal): PD após recalibração.
        faixa_pd (str | None): Faixa de PD em que o cliente foi classificado.
        alpha (Decimal): Fator alpha aplicado ao cliente.
        lgd (Decimal | None): Loss given default do cliente.
        retorno_esperado (Decimal | None): Retorno esperado calculado.
        pi_unit (Decimal | None): Lucro unitário (pi) do cliente.
        p (Decimal | None): Probabilidade associada ao cliente.
        l_otimo_lp (Decimal | None): Limite ótimo obtido pelo LP.
        l_final (Decimal | None): Limite final após pós-processamento.
        lucro_lp (Decimal | None): Lucro estimado pelo LP.
        lucro_realizado (Decimal | None): Lucro realizado.
        elegivel (bool): Indica se o cliente é elegível.
        aprovado (bool): Indica se o cliente foi aprovado.
        motivo_rejeicao (str | None): Motivo da rejeição, quando aplicável.
    """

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
