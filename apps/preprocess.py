import pandas as pd


def _pick_capacity_column(df):
    if "delta_capacidade_pagamento" in df.columns:
        return "delta_capacidade_pagamento"
    if "capacidade_pagamento" in df.columns:
        return "capacidade_pagamento"
    raise KeyError("Nenhuma coluna de capacidade encontrada (delta_capacidade_pagamento/capacidade_pagamento)")


def preprocess(df, r, u, lgd):
    df = df.copy()

    # Filtro de elegibilidade
    if "flag_filtros" in df.columns:
        df = df[df["flag_filtros"].fillna(0).astype(int) != 1]

    # Coeficientes base
    if "pd_produto" not in df.columns:
        raise KeyError("Coluna obrigatoria ausente: pd_produto")
    if "score_propensao_contrato" not in df.columns:
        raise KeyError("Coluna obrigatoria ausente: score_propensao_contrato")

    df["PD"] = pd.to_numeric(df["pd_produto"], errors="coerce")
    df["p"] = pd.to_numeric(df["score_propensao_contrato"], errors="coerce").clip(0, 1)

    cap_col = _pick_capacity_column(df)
    df["C"] = pd.to_numeric(df[cap_col], errors="coerce")

    # Filtra registros incompletos
    df = df.dropna(subset=["PD", "p", "C"])

    # Filtro de retorno esperado positivo (pre-processamento)
    df["pi_unit"] = (r * u) - (df["PD"] * lgd)
    df = df[df["pi_unit"] > 0]

    return df
