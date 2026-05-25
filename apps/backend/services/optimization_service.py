from decimal import Decimal
from typing import Any


class OptimizationService:
    async def run_optimization(self, execucao_id: int, parametros: dict[str, Any]) -> list[dict[str, Any]]:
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
        if value < Decimal("0.03000000"):
            return "baixa"
        if value < Decimal("0.08000000"):
            return "media"
        return "alta"
