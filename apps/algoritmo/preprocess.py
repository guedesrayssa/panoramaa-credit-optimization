import numpy as np
import pandas as pd

# Tabela de recalibração (seção 5.1.2): (pd_min, pd_max, cal_min, cal_max)
# Faixas onde cal_min == cal_max são constantes; onde diferem, há interpolação linear.
_FAIXAS_RECALIBRACAO = [
    (0.02, 0.04, 0.0000, 0.0000),
    (0.05, 0.14, 0.0196, 0.0196),
    (0.15, 0.15, 0.0273, 0.0273),
    (0.16, 0.17, 0.0389, 0.0389),
    (0.18, 0.20, 0.0412, 0.0412),
    (0.21, 0.24, 0.0462, 0.0469),
    (0.25, 0.28, 0.0575, 0.0575),
    (0.29, 0.30, 0.0656, 0.0656),
    (0.31, 0.36, 0.0770, 0.0819),
    (0.37, 0.43, 0.0957, 0.0957),
    (0.44, 0.45, 0.1410, 0.1410),
    (0.46, 0.57, 0.2143, 0.2154),
    (0.58, 0.61, 0.2500, 0.2500),
    (0.62, 0.62, 0.2619, 0.2619),
]
_PD_SATURACAO = 0.2857  # pd_produto >= 0.63


def recalibrar_pd(serie_pd):
    """Mapeia pd_produto bruta para PD calibrada Y1 conforme tabela de recalibração (seção 5.1.2)."""
    pd_raw = np.array(pd.to_numeric(serie_pd, errors="coerce"), dtype=float)
    pd_cal = np.zeros_like(pd_raw)

    for pd_min, pd_max, cal_min, cal_max in _FAIXAS_RECALIBRACAO:
        mask = (pd_raw >= pd_min) & (pd_raw <= pd_max)
        if not mask.any():
            continue
        if pd_max > pd_min:
            t = (pd_raw[mask] - pd_min) / (pd_max - pd_min)
            pd_cal[mask] = cal_min + t * (cal_max - cal_min)
        else:
            pd_cal[mask] = cal_min

    pd_cal[pd_raw >= 0.63] = _PD_SATURACAO

    return pd.Series(pd_cal, index=serie_pd.index)


def calcular_alpha(pd_calibrada):
    """Retorna multiplicador de alavancagem de risco (α) conforme faixa de PD calibrada Y1 (seção 5.1.3)."""
    if isinstance(pd_calibrada, (pd.Series, np.ndarray)):
        return np.select(
            [pd_calibrada <= 0.02, pd_calibrada <= 0.05, pd_calibrada <= 0.10, pd_calibrada <= 0.20],
            [1.50, 1.20, 1.00, 0.60],
            default=0.30
        )
    if pd_calibrada <= 0.02:
        return 1.50
    elif pd_calibrada <= 0.05:
        return 1.20
    elif pd_calibrada <= 0.10:
        return 1.00
    elif pd_calibrada <= 0.20:
        return 0.60
    return 0.30


def _pick_capacity_column(df):
    if "delta_capacidade_pagamento" in df.columns:
        return "delta_capacidade_pagamento"
    if "capacidade_pagamento" in df.columns:
        return "capacidade_pagamento"
    raise KeyError("Nenhuma coluna de capacidade encontrada (delta_capacidade_pagamento/capacidade_pagamento)")


def preprocess(df, r, u, lgd, T=12, *, flag_enabled=False):
    df = df.copy()

    # Filtro de elegibilidade (seção 5.1.1)
    if flag_enabled and "flag_filtros" in df.columns:
        df = df[df["flag_filtros"].fillna(0).astype(int) != 1]

    if "pd_produto" not in df.columns:
        raise KeyError("Coluna obrigatoria ausente: pd_produto")
    if "score_propensao_contrato" not in df.columns:
        raise KeyError("Coluna obrigatoria ausente: score_propensao_contrato")

    # Recalibração de PD (seção 5.1.2)
    df["PD"] = recalibrar_pd(pd.to_numeric(df["pd_produto"], errors="coerce"))

    df["p"] = pd.to_numeric(df["score_propensao_contrato"], errors="coerce").clip(0, 1)

    cap_col = _pick_capacity_column(df)
    df["C"] = pd.to_numeric(df[cap_col], errors="coerce")

    # Multiplicador de alavancagem de risco (seção 5.1.3)
    df["alpha"] = calcular_alpha(df["PD"])

    # Filtra registros incompletos
    df = df.dropna(subset=["PD", "p", "C"])

    # Filtro de retorno esperado positivo com anualização T (seção 5.1.4)
    df["pi_unit"] = (T * r * u) - (df["PD"] * lgd)
    df = df[df["pi_unit"] > 0]

    return df
