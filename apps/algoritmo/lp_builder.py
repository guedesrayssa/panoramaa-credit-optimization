import numpy as np

def build_lp(df, r, u, lgd, l_min, l_max, pd_fin_ref):
    n = len(df)
    if n == 0:
        return None

    # float64 para manter compatibilidade numerica com OR-Tools e o Simplex proprio
    c   = (df["p"] * df["pi_unit"]).to_numpy(dtype=float)
    cap = np.minimum(
        df["alpha"].to_numpy(dtype=float) * df["C"].to_numpy(dtype=float),
        float(l_max),
    )

    # Unica restricao de acoplamento — 1 × n (antes era (n+1) × n)
    A = (df["PD"].to_numpy(dtype=float) - float(pd_fin_ref)).reshape(1, n)
    b = np.array([0.0])

    # Bounds por cliente com o cap correto (antes usava l_max global)
    bounds = [(0.0, float(ci)) for ci in cap]

    return {"c": c, "A": A, "b": b, "bounds": bounds, "cap": cap}