"""Interface de linha de comando do otimizador de limite de crédito.

Este módulo é responsável por:
- Carregar a base de clientes (CSV/Parquet ou dados mock).
- Orquestrar o pipeline: pré-processamento, montagem do LP, solver e
  pós-processamento.
- Imprimir um resumo da otimização e exportar o detalhamento por cliente em CSV.

Exemplo de uso:
    python -m algoritmo --data base.parquet --solver bounded_simplex
"""

import argparse
import os

import numpy as np
import pandas as pd

from .lp_builder import build_lp
from .mock_data import load_mock_data
from .postprocess import postprocess
from .preprocess import preprocess
from .solvers.factory import get_solver, solvers_disponiveis


def load_data(path):
    """Carrega a base de clientes a partir de um arquivo CSV ou Parquet.

    O formato é inferido pela extensão do arquivo.

    Args:
        path (str): Caminho do arquivo de dados (.csv, .parquet ou .pq).

    Returns:
        pandas.DataFrame: Base carregada.

    Raises:
        ValueError: Se a extensão do arquivo não for suportada.
    """
    _, ext = os.path.splitext(path)
    ext = ext.lower()
    if ext == ".csv":
        return pd.read_csv(path)
    if ext in {".parquet", ".pq"}:
        return pd.read_parquet(path)
    raise ValueError(f"Formato nao suportado: {ext}")


def main():
    """Executa o pipeline completo de otimização via linha de comando.

    Faz o parsing dos argumentos, carrega os dados (mock ou arquivo), aplica
    o pré-processamento, monta o LP, resolve com o solver escolhido e roda o
    pós-processamento. Ao final imprime um resumo (iterações, tempo, PD média,
    valor objetivo, aprovados/recusados) e exporta o detalhamento por cliente
    em CSV. Os parâmetros de negócio (r, u, lgd, T, l_min, l_max, pd_fin_ref,
    pd_ref) usam os valores de referência do modelo.

    Returns:
        None: Escreve resultados no stdout e no arquivo de saída. Retorna
        cedo, sem exportar, se nenhum cliente for elegível após os filtros.
    """
    parser = argparse.ArgumentParser(description="Otimizador de limite de credito")
    parser.add_argument(
        "--data", default=os.getenv("DATA_PATH", "base_ref_M2_v2.parquet")
    )
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--mock", action="store_true")
    parser.add_argument(
        "--output",
        default="resultados_otimizacao.csv",
        help="Caminho do CSV com detalhamento por cliente",
    )
    parser.add_argument(
        "--flag_enabled",
        action="store_true",
        help="Aplica o filtro de flag_filtros no preprocessamento",
    )
    parser.add_argument(
        "--solver",
        choices=solvers_disponiveis(),
        default="bounded_simplex",
        help="Solver a utilizar (padrao: bounded_simplex)",
    )
    args = parser.parse_args()

    r          = 0.0175
    u          = 0.75
    lgd        = 0.80
    T          = 12
    l_min      = 200
    l_max      = 25_000
    pd_fin_ref = 0.02
    pd_ref     = 0.08

    if args.mock:
        df = load_mock_data()
    else:
        df = load_data(args.data)

    if args.limit:
        df = df.head(args.limit)

    base_count = len(df)
    df_s = preprocess(df, r, u, lgd, T, flag_enabled=args.flag_enabled)
    lp   = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)

    if lp is None:
        print("Nenhum cliente elegivel para otimizacao apos filtros.")
        return

    solver   = get_solver(args.solver)
    max_iter = len(df_s) * 3
    result   = solver.solve(lp["c"], lp["A"], lp["b"], lp["bounds"],
                            max_iter=max_iter)
    x, z     = result.x, result.z

    out, z, pd_media = postprocess(df_s, (x, z), l_min, pd_ref)

    pre_removed = base_count - len(df_s)
    post_floor  = int(((out["L_star"] > 0) & (out["L_star"] < l_min)).sum())

    out["status"] = np.where(out["L_star"] >= l_min, "ACEITO", "RECUSADO")
    out["motivo"] = np.where(
        out["L_star"] >= l_min,
        "Aprovado (L_star >= L_min)",
        "Nao aprovado (L_star < L_min)",
    )

    def _fmt_money(value):
        """Formata um valor numérico como moeda no padrão brasileiro (R$).

        Converte o separador de milhar para "." e o decimal para ",", usando
        um marcador temporário ("X") para trocar os símbolos sem conflito.

        Args:
            value (float): Valor monetário a formatar.

        Returns:
            str: Valor formatado, ex.: "R$ 1.234,56".
        """
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    view           = out.copy()
    view["C"]      = view["C"].apply(_fmt_money)
    view["L_star"] = view["L_star"].apply(_fmt_money)
    cols = ["token", "PD", "p", "C", "pi_unit", "L_star", "status", "motivo"]
    cols = [c for c in cols if c in view.columns]

    print("\nResumo da otimizacao")
    print(f"Solver utilizado:             {args.solver}")
    print(f"Iteracoes:                    {result.n_iteracoes}")
    print(f"Tempo de execucao:            {result.tempo_ms:.1f} ms")
    print(f"Filtro flag_filtros aplicado: {args.flag_enabled}")
    print(f"Total clientes analisados:    {len(out)}")
    print(f"Clientes removidos no pre-processamento:     {pre_removed}")
    print(f"Clientes ajustados no pos-processamento (piso): {post_floor}")
    print(f"Clientes aprovados: {(out['status'] == 'ACEITO').sum()}")
    print(f"Clientes recusados: {(out['status'] == 'RECUSADO').sum()}")
    print(f"PD media (pos-processamento): {pd_media:.6f}")
    print(f"Valor objetivo: {_fmt_money(z)}")
    print("\nDetalhamento por cliente")
    view[cols].to_csv(args.output, index=False)
    print(f"\nDetalhamento exportado para: {args.output}  ({len(out)} linhas)")


if __name__ == "__main__":
    main()
