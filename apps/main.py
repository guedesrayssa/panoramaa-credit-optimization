import argparse
import os

import numpy as np
import pandas as pd

import algoritmo_simplex as s


def _pick_capacity_column(df):
	if "delta_capacidade_pagamento" in df.columns:
		return "delta_capacidade_pagamento"
	if "capacidade_pagamento" in df.columns:
		return "capacidade_pagamento"
	raise KeyError("Nenhuma coluna de capacidade encontrada (delta_capacidade_pagamento/capacidade_pagamento)")


def load_data(path):
	return pd.read_parquet(path)


def load_mock_data():
	data = [
		{
			"token": "mock_A",
			"pd_produto": 0.012,
			"score_propensao_contrato": 0.85,
			"capacidade_pagamento": 3000,
			"flag_filtros": 0,
		},
		{
			"token": "mock_B",
			"pd_produto": 0.028,
			"score_propensao_contrato": 0.65,
			"capacidade_pagamento": 1800,
			"flag_filtros": 0,
		},
		{
			"token": "mock_C",
			"pd_produto": 0.045,
			"score_propensao_contrato": 0.40,
			"capacidade_pagamento": 2500,
			"flag_filtros": 0,
		},
		{
			"token": "mock_D",
			"pd_produto": 0.009,
			"score_propensao_contrato": 0.92,
			"capacidade_pagamento": 5200,
			"flag_filtros": 0,
		},
		{
			"token": "mock_E",
			"pd_produto": 0.018,
			"score_propensao_contrato": 0.55,
			"capacidade_pagamento": 1200,
			"flag_filtros": 0,
		},
	]

	return pd.DataFrame(data)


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


def build_lp(df, r, u, lgd, l_min, l_max, pd_fin_ref):
	# Conjunto S
	n = len(df)
	if n == 0:
		return None

	# Objetivo: c_i = p_i * (r*u - PD_i*LGD)
	c = (df["p"] * df["pi_unit"]).to_numpy(dtype=float)

	# Limite por capacidade (cap) e L_max
	cap = np.minimum(df["C"].to_numpy(dtype=float), float(l_max))

	# Restricoes A_ub x <= b_ub
	# 1) L_i <= cap_i
	A_cap = np.eye(n)
	b_cap = cap.copy()

	# 2) PD financeira: sum (PD_i - PD_fin_ref) * L_i <= 0
	A_pd = (df["PD"].to_numpy(dtype=float) - float(pd_fin_ref)).reshape(1, n)
	b_pd = np.array([0.0])

	A = np.vstack([A_cap, A_pd])
	b = np.concatenate([b_cap, b_pd])

	# Bounds (non-negativity)
	bounds = [(0.0, float(l_max)) for _ in range(n)]

	return {
		"c": c,
		"A": A,
		"b": b,
		"bounds": bounds,
		"cap": cap,
	}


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


def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("--data", default=os.getenv("DATA_PATH", "base_ref_M2_v2.parquet"))
	parser.add_argument("--limit", type=int, default=None)
	parser.add_argument("--mock", action="store_true")
	args = parser.parse_args()

	# Parametros globais (conforme modelagem atual)
	r = 0.0175
	u = 0.75
	lgd = 0.80
	l_min = 200
	l_max = 25_000
	pd_fin_ref = 0.02
	pd_ref = 0.08

	if args.mock:
		df = load_mock_data()
	else:
		df = load_data(args.data)
		if args.limit:
			df = df.head(args.limit)

	df_s = preprocess(df, r, u, lgd)
	lp = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)

	if lp is None:
		print("Nenhum cliente elegivel para otimizacao apos filtros.")
		return

	x, z = s.simplex(lp["c"], lp["A"], lp["b"])
	out, z, pd_media = postprocess(df_s, (x, z), l_min, pd_ref)

	print(f"Total clientes otimizados: {len(out)}")
	print(f"PD media (pos-processamento): {pd_media:.6f}")
	print(f"Valor objetivo: {z:.6f}")


if __name__ == "__main__":
	main()