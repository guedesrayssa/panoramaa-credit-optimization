import numpy as np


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

	bounds = [(0.0, float(l_max)) for _ in range(n)]

	return {
		"c": c,
		"A": A,
		"b": b,
		"bounds": bounds,
		"cap": cap,
	}
