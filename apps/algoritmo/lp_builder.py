import numpy as np

def build_lp(df, r, u, lgd, l_min, l_max, pd_fin_ref):
    n = len(df)
    if n == 0:
        return None

    # float32 em vez de float64: corta o uso de RAM do tableau pela metade,
    # evitando que o Windows use swap (disco) em bases com milhoes de clientes
    c   = (df["p"] * df["pi_unit"]).to_numpy(dtype=np.float32)
    cap = np.minimum(
        df["alpha"].to_numpy(dtype=np.float32) * df["C"].to_numpy(dtype=np.float32),
        np.float32(l_max),
    )

    # Unica restricao de acoplamento — 1 × n (antes era (n+1) × n)
    A = (df["PD"].to_numpy(dtype=np.float32) - np.float32(pd_fin_ref)).reshape(1, n)
    b = np.array([0.0], dtype=np.float32)

    # Bounds por cliente com o cap correto (antes usava l_max global)
    bounds = [(0.0, float(ci)) for ci in cap]

    return {"c": c, "A": A, "b": b, "bounds": bounds, "cap": cap}