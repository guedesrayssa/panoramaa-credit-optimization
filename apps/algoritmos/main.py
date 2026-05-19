import argparse
import os

import numpy as np
import pandas as pd

import algoritmo_simplex as s
from mock_data import load_mock_data
from postprocess import postprocess
from preprocess import preprocess


def load_data(path):
	return pd.read_parquet(path)


def build_lp(df, r, u, lgd, l_min, l_max, pd_fin_ref):
	# Conjunto S
	n = len(df)
	if n == 0:
		return None

	# Objetivo: c_i = p_i * (r*u - PD_i*LGD)
	c = (df["p"] * df["pi_unit"]).to_numpy(dtype=float)

	# Limite por capacidade ajustado pelo multiplicador alpha e L_max (R1, seção 5.1.3)
	cap = np.minimum(df["alpha"].to_numpy(dtype=float) * df["C"].to_numpy(dtype=float), float(l_max))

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
	T = 12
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

	base_count = len(df)

	df_s = preprocess(df, r, u, lgd, T)
	lp = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)

	if lp is None:
		print("Nenhum cliente elegivel para otimizacao apos filtros.")
		return

	x, z = s.simplex(lp["c"], lp["A"], lp["b"])
	out, z, pd_media = postprocess(df_s, (x, z), l_min, pd_ref)

	pre_removed = base_count - len(df_s)
	post_floor = int(((out["L_star"] > 0) & (out["L_star"] < l_min)).sum())

	# Log amigavel com explicacao por cliente
	out["status"] = np.where(out["L_star"] >= l_min, "ACEITO", "RECUSADO")
	out["motivo"] = np.where(
		out["L_star"] >= l_min,
		"Aprovado (L_star >= L_min)",
		"Nao aprovado (L_star < L_min)",
	)

	def _fmt_money(value):
		return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

	# Tabela amigavel com colunas monetarias formatadas
	view = out.copy()
	view["C"] = view["C"].apply(_fmt_money)
	view["L_star"] = view["L_star"].apply(_fmt_money)

	cols = ["token", "PD", "p", "C", "pi_unit", "L_star", "status", "motivo"]
	cols = [c for c in cols if c in view.columns]

	print("\nResumo da otimizacao")
	print(f"Total clientes analisados: {len(out)}")
	print(f"Clientes removidos no pre-processamento: {pre_removed}")
	print(f"Clientes ajustados no pos-processamento (piso): {post_floor}")
	print(f"Clientes aprovados: {(out['status'] == 'ACEITO').sum()}")
	print(f"Clientes recusados: {(out['status'] == 'RECUSADO').sum()}")
	print(f"PD media (pos-processamento): {pd_media:.6f}")
	print(f"Valor objetivo: {_fmt_money(z)}")
	print("\nDetalhamento por cliente")
	print(view[cols].to_string(index=False))


if __name__ == "__main__":
	main()