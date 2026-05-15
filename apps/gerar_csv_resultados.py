""""
Este arquivo tem como finalidade exportar os resultados do algoritmo para uma arquivo .csv.
Sendo possível realizar uma analise detalhade a aprofundade dos dados
"""

import os
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))

import algoritmo_simplex as s
from mock_data import load_mock_data
from preprocess import preprocess, recalibrar_pd, calcular_alpha
from postprocess import postprocess


def build_lp(df, r, u, lgd, l_min, l_max, pd_fin_ref):
    n = len(df)
    if n == 0:
        return None

    c = (df["p"] * df["pi_unit"]).to_numpy(dtype=float)
    cap = np.minimum(df["alpha"].to_numpy(dtype=float) * df["C"].to_numpy(dtype=float), float(l_max))

    A_cap = np.eye(n)
    b_cap = cap.copy()

    A_pd = (df["PD"].to_numpy(dtype=float) - float(pd_fin_ref)).reshape(1, n)
    b_pd = np.array([0.0])

    A = np.vstack([A_cap, A_pd])
    b = np.concatenate([b_cap, b_pd])

    return {"c": c, "A": A, "b": b, "cap": cap}


def main():
    r = 0.0175
    u = 0.75
    lgd = 0.80
    T = 12
    l_min = 200
    l_max = 25_000
    pd_fin_ref = 0.02
    pd_ref = 0.08

    df_raw = load_mock_data()

    # Calcula colunas intermediárias para todos os 20 clientes (mesmo os filtrados)
    df_all = df_raw.copy()
    df_all["PD"] = recalibrar_pd(pd.to_numeric(df_all["pd_produto"], errors="coerce"))
    df_all["p"] = pd.to_numeric(df_all["score_propensao_contrato"], errors="coerce").clip(0, 1)
    df_all["C"] = pd.to_numeric(df_all["capacidade_pagamento"], errors="coerce")
    df_all["alpha"] = df_all["PD"].apply(calcular_alpha)
    df_all["pi_unit"] = (T * r * u) - (df_all["PD"] * lgd)

    # Determina motivo do filtro para cada cliente
    def motivo_filtro(row):
        if row.get("flag_filtros", 0) == 1:
            return "flag_filtros=1"
        if pd.isna(row["PD"]) or pd.isna(row["p"]) or pd.isna(row["C"]):
            return "dados_incompletos"
        if row["pi_unit"] <= 0:
            return "pi_unit<=0"
        return None

    df_all["motivo_filtro"] = df_all.apply(motivo_filtro, axis=1)

    # Executa otimização apenas nos elegíveis
    df_s = preprocess(df_raw, r, u, lgd, T)
    lp = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)

    z_final = 0.0
    pd_media = 0.0

    if lp is not None:
        x, z = s.simplex(lp["c"], lp["A"], lp["b"])
        out, _, pd_media = postprocess(df_s, (x, z), l_min, pd_ref)
        out["status"] = np.where(out["L_star"] >= l_min, "ACEITO", "RECUSADO")
        out["cap_ajustada"] = lp["cap"]
        out["c_i"] = out["p"] * out["pi_unit"]
        out["Z_i"] = out["L_star"] * out["c_i"]
        # Z_final recalculado a partir do L_star real (após arredondamento/filtragem do postprocess)
        z_final = float(out["Z_i"].sum())

        # Mescla resultado nos elegíveis de volta ao df_all
        df_all = df_all.merge(
            out[["token", "L_star", "status", "cap_ajustada", "c_i", "Z_i"]],
            on="token", how="left"
        )
    else:
        df_all["L_star"] = np.nan
        df_all["status"] = np.nan
        df_all["cap_ajustada"] = np.nan
        df_all["c_i"] = np.nan
        df_all["Z_i"] = np.nan

    # Clientes filtrados recebem status FILTRADO
    df_all["status"] = df_all.apply(
        lambda r: r["motivo_filtro"] if pd.notna(r["motivo_filtro"]) else r.get("status", np.nan),
        axis=1
    )
    df_all["L_star"] = df_all["L_star"].fillna(0.0)
    df_all["Z_total"] = z_final
    df_all["pd_media_portfolio"] = pd_media

    colunas_csv = [
        "token",
        "grupo_amostra",
        "flag_filtros",
        # Entrada bruta
        "pd_produto",
        "score_propensao_contrato",
        "capacidade_pagamento",
        # Após pré-processamento
        "PD",            # PD recalibrada
        "p",             # propensão normalizada
        "C",             # capacidade de pagamento usada
        "alpha",         # multiplicador de alavancagem
        "pi_unit",       # retorno esperado unitário (T*r*u - PD*LGD)
        "cap_ajustada",  # min(alpha * C, L_max)
        # Coeficiente objetivo e contribuição individual
        "c_i",           # p * pi_unit (coeficiente objetivo por cliente)
        "Z_i",           # L_star * c_i (contribuição individual ao Z)
        # Resultado da otimização
        "L_star",        # limite ótimo atribuído
        "status",        # ACEITO / RECUSADO / motivo filtro
        # Métricas globais da rodada
        "pd_media_portfolio",
        "Z_total",
    ]
    colunas_csv = [c for c in colunas_csv if c in df_all.columns]

    output_path = os.path.join(os.path.dirname(__file__), "resultados_otimizacao.csv")
    df_all[colunas_csv].to_csv(output_path, index=False, float_format="%.6f")
    print(f"\nCSV gerado: {output_path}")
    print(f"Total de clientes exportados: {len(df_all)}")
    print(f"Z final (valor objetivo): {z_final:.6f}")
    print(f"PD media do portfolio: {pd_media:.6f}")
    print(f"\nDistribuição de status:")
    print(df_all["status"].value_counts().to_string())


if __name__ == "__main__":
    main()
