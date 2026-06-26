"""Pós-processamento da solução do LP de crédito.

Este módulo é responsável por:
- Aplicar o piso de limite (zerar limites abaixo de l_min).
- Garantir que o limite não exceda a capacidade de pagamento do cliente.
- Arredondar os limites para múltiplos comerciais sem ultrapassar a capacidade.
- Controlar a PD média da carteira via corte bottom-up.
- Recalcular o valor objetivo final com os limites ajustados.
"""

import numpy as np


def postprocess(df, solution, l_min, pd_ref):
    """Ajusta a solução do solver às regras de negócio e recalcula o lucro.

    A partir dos limites ótimos do LP, aplica em ordem: (1) piso de limite,
    zerando valores entre 0 e l_min; (2) clamp na capacidade ``C``; (3)
    arredondamento para o múltiplo de 50 mais próximo, recuando para o
    múltiplo inferior quando o arredondamento para cima estouraria a
    capacidade; (4) reaplicação do piso. Em seguida, controla a PD média:
    enquanto a PD média da carteira ofertada exceder ``pd_ref``, zera o
    limite do cliente de maior PD (corte bottom-up) até voltar ao limite.
    Por fim, recalcula o valor objetivo com os limites efetivos, pois o
    arredondamento e os cortes alteram o lucro em relação ao ótimo do LP.

    Args:
        df (pandas.DataFrame): Base pré-processada com colunas ``C``, ``PD``,
            ``p`` e ``pi_unit``.
        solution (tuple): Par ``(x, z)`` com os limites ótimos e o valor
            objetivo retornados pelo solver.
        l_min (float): Limite mínimo aceitável para oferta.
        pd_ref (float): PD média máxima tolerada na carteira ofertada.

    Returns:
        tuple[pandas.DataFrame, float, float]: DataFrame com ``L_star``
        ajustado, o valor objetivo recalculado e a PD média final.

    Raises:
        KeyError: Se faltarem as colunas ``C``, ``p`` ou ``pi_unit``.
    """
    x, z = solution

    out = df.copy()
    out["L_star"] = x

    # Aplicar piso de limite
    out.loc[(out["L_star"] > 0) & (out["L_star"] < l_min), "L_star"] = 0.0

    # Garante que o limite nao excede a capacidade de pagamento
    if "C" not in out.columns:
        raise KeyError("Coluna obrigatoria ausente: C")

    # Garante que o limite não excede a capacidade e nunca seja inferior a zero (evita limites negativos)
    out["L_star"] = np.maximum(0.0, np.minimum(out["L_star"], out["C"].astype(float)))

    # Arredondar limites para o multiplo de 500 mais proximo, sem subir acima da capacidade
    step = 50.0
    mask = out["L_star"] >= l_min
    rounded = np.round(out.loc[mask, "L_star"] / step) * step
    rounded_down = np.floor(out.loc[mask, "L_star"] / step) * step
    out.loc[mask, "L_star"] = np.where(
        rounded <= out.loc[mask, "C"],
        rounded,
        rounded_down,
    )

    # Reaplica piso apos arredondamento
    out.loc[(out["L_star"] > 0) & (out["L_star"] < l_min), "L_star"] = 0.0

    # Monitorar inadimplencia fisica (PD media) e aplicar corte bottom-up se necessario
    offered = out[out["L_star"] >= l_min]
    pd_media = offered["PD"].mean() if not offered.empty else 0.0

    if pd_media > pd_ref:
        for idx in offered.sort_values("PD", ascending=False).index:
            out.loc[idx, "L_star"] = 0.0
            offered = out[out["L_star"] >= l_min]
            pd_media = offered["PD"].mean() if not offered.empty else 0.0
            if pd_media <= pd_ref:
                break

    # Recalcular z com os limites ajustados para refletir o lucro final do pipeline
    if "p" not in out.columns or "pi_unit" not in out.columns:
        raise KeyError("Colunas obrigatorias ausentes: p e/ou pi_unit")

    z_final = float((out["L_star"] * out["p"] * out["pi_unit"]).sum())

    return out, z_final, pd_media
