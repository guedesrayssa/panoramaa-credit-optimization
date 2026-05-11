def postprocess(df, solution, l_min, pd_ref):
    x, z = solution

    out = df.copy()
    out["L_star"] = x

    # Aplicar piso de limite
    out.loc[(out["L_star"] > 0) & (out["L_star"] < l_min), "L_star"] = 0.0

    # Monitorar inadimplencia fisica (PD media)
    offered = out[out["L_star"] >= l_min]
    pd_media = offered["PD"].mean() if not offered.empty else 0.0

    return out, z, pd_media
