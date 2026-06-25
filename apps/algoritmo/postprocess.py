import numpy as np


def postprocess(df, solution, l_min, pd_ref):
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
