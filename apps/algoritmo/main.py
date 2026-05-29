import argparse
import os

import numpy as np
import pandas as pd

import algoritmo_simplex as s
from lp_builder import build_lp
from mock_data import load_mock_data
from postprocess import postprocess
from preprocess import preprocess


def load_data(path):
	_, ext = os.path.splitext(path)
	ext = ext.lower()
	if ext == ".csv":
		return pd.read_csv(path)
	if ext in {".parquet", ".pq"}:
		return pd.read_parquet(path)
	raise ValueError(f"Formato nao suportado: {ext}")
def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("--data", default=os.getenv("DATA_PATH", "base_ref_M2_v2.parquet"))
	parser.add_argument("--limit", type=int, default=None)
	parser.add_argument("--mock", action="store_true")
	parser.add_argument("--output", default="resultados_otimizacao.csv",
                        help="Caminho do CSV com detalhamento por cliente")
	parser.add_argument("--flag_enabled", action="store_true",
		help="Aplica o filtro de flag_filtros no preprocessamento")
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

	df_s = preprocess(df, r, u, lgd, T, flag_enabled=args.flag_enabled)
	lp = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)

	if lp is None:
		print("Nenhum cliente elegivel para otimizacao apos filtros.")
		return

	max_iter = len(df_s) * 3
	x, z = s.simplex(lp["c"], lp["A"], lp["b"], bounds=lp["bounds"], max_iter=max_iter)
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
	print(f"Filtro flag_filtros aplicado: {args.flag_enabled}")
	print(f"Total clientes analisados: {len(out)}")
	print(f"Clientes removidos no pre-processamento: {pre_removed}")
	print(f"Clientes ajustados no pos-processamento (piso): {post_floor}")
	print(f"Clientes aprovados: {(out['status'] == 'ACEITO').sum()}")
	print(f"Clientes recusados: {(out['status'] == 'RECUSADO').sum()}")
	print(f"PD media (pos-processamento): {pd_media:.6f}")
	print(f"Valor objetivo: {_fmt_money(z)}")
	print("\nDetalhamento por cliente")
	view[cols].to_csv(args.output, index=False)
	print(f"\nDetalhamento por cliente exportado para: {args.output}  ({len(out)} linhas)")


if __name__ == "__main__":
	main()