"""Módulo de serviço de otimização (geração mock de resultados).

Este módulo é responsável por:
- Produzir um conjunto de resultados sintéticos por cliente para uma execução
- Derivar métricas de crédito (PD recalibrada, faixa de PD, lucros) de forma
  determinística para fins de desenvolvimento e teste
- Classificar clientes em elegíveis/aprovados e atribuir motivo de rejeição

Exemplo de uso:
    >>> service = OptimizationService()
    >>> resultados = await service.run_optimization(execucao_id=1, parametros={"mock_total_clientes": 10})
"""

from decimal import Decimal
from typing import Any


class OptimizationService:
    """Gera resultados mock de otimização por cliente.

    Esta classe produz dados sintéticos e determinísticos de otimização de
    crédito, usados como substituto do solver real em ambientes de
    desenvolvimento e teste. Não possui dependências externas injetadas.
    """

    async def run_optimization(self, execucao_id: int, parametros: dict[str, Any]) -> list[dict[str, Any]]:
        """Gera resultados sintéticos por cliente para uma execução.

        Constrói uma lista determinística de resultados, calculando PD
        original e recalibrada, elegibilidade, aprovação, valores de lucro
        (LP e realizado) e o motivo de rejeição quando aplicável. O número de
        clientes é limitado ao intervalo [1, 100] para manter cargas mock
        razoáveis.

        Args:
            execucao_id (int): ID da execução à qual os resultados pertencem.
            parametros (dict[str, Any]): Parâmetros da otimização; usa
                'mock_total_clientes' (int) para o número de clientes e 'lgd'
                para a Loss Given Default aplicada a cada linha.

        Returns:
            list[dict[str, Any]]: Lista de resultados por cliente, cada um com
            métricas de crédito e classificação de aprovação.
        """
        total = int(parametros.get("mock_total_clientes", 5))
        total = max(1, min(total, 100))
        rows: list[dict[str, Any]] = []

        for index in range(total):
            pd_original = Decimal("0.02000000") + Decimal(index) * Decimal("0.01800000")
            pd_recalibrada = min(pd_original + Decimal("0.00500000"), Decimal("0.99000000"))
            aprovado = index % 4 != 3 and pd_recalibrada < Decimal("0.08000000")
            elegivel = pd_recalibrada < Decimal("0.12000000")
            pi_unit = Decimal("0.03500000") - pd_recalibrada * Decimal("0.12000000")
            p = Decimal("0.75000000")
            l_otimo_lp = Decimal("2500.0000") + Decimal(index) * Decimal("550.0000")
            l_final = l_otimo_lp.quantize(Decimal("0.01")) if aprovado else None
            lucro_lp = (pi_unit * p * l_otimo_lp).quantize(Decimal("0.0001"))
            lucro_realizado = (pi_unit * p * l_final).quantize(Decimal("0.0001")) if aprovado else Decimal("0.0000")

            if not elegivel:
                motivo = "flag_filtro"
            elif not aprovado and pi_unit <= 0:
                motivo = "retorno_negativo"
            elif not aprovado:
                motivo = "pd_alta_pos_processamento"
            else:
                motivo = None

            rows.append(
                {
                    "execucao_id": execucao_id,
                    "cliente_id": f"CLI-{index + 1:05d}",
                    "pd_original": pd_original.quantize(Decimal("0.00000001")),
                    "pd_recalibrada": pd_recalibrada.quantize(Decimal("0.00000001")),
                    "faixa_pd": self._faixa_pd(pd_recalibrada),
                    "alpha": Decimal("1.000000"),
                    "lgd": Decimal(str(parametros.get("lgd", "0.80"))).quantize(Decimal("0.01")),
                    "retorno_esperado": Decimal("0.1200"),
                    "pi_unit": pi_unit.quantize(Decimal("0.00000001")),
                    "p": p,
                    "l_otimo_lp": l_otimo_lp,
                    "l_final": l_final,
                    "lucro_lp": lucro_lp,
                    "lucro_realizado": lucro_realizado,
                    "elegivel": elegivel,
                    "aprovado": aprovado,
                    "motivo_rejeicao": motivo,
                }
            )

        return rows

    @staticmethod
    def _faixa_pd(value: Decimal) -> str:
        """Classifica um valor de PD recalibrada em faixa de risco.

        Args:
            value (Decimal): Probabilidade de default recalibrada.

        Returns:
            str: Faixa de risco: 'baixa' (< 0.03), 'media' (< 0.08) ou 'alta'.
        """
        if value < Decimal("0.03000000"):
            return "baixa"
        if value < Decimal("0.08000000"):
            return "media"
        return "alta"
