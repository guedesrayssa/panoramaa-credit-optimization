"""
benchmark_complexidade.py
=========================
Mede empiricamente o numero de iteracoes do Simplex e do laco bottom-up
em funcao do tamanho N da entrada, usando a base de dados real.

Gera dois graficos:
  1. Iteracoes vs N (Simplex + bottom-up) com curvas teoricas O(N) e O(N^2)
  2. Tempo de execucao vs N

Uso (da pasta apps/algoritmo):
    python benchmark_complexidade.py --data ../../amostra.parquet
"""

import argparse
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")          # renderiza sem abrir janela
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

# ── importa os modulos do proprio pipeline ────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))
import algoritmo_simplex as _s_orig
from lp_builder import build_lp
from preprocess import preprocess

# ─────────────────────────────────────────────────────────────────────────────
# Parametros globais (espelha main.py)
# ─────────────────────────────────────────────────────────────────────────────
R, U, LGD, T = 0.0175, 0.75, 0.80, 12
L_MIN, L_MAX  = 200, 25_000
PD_FIN_REF    = 0.02
PD_REF        = 0.08


# ─────────────────────────────────────────────────────────────────────────────
# Versao instrumentada do Simplex — devolve (x, z, n_iter_simplex)
# ─────────────────────────────────────────────────────────────────────────────
def simplex_instrumented(c, A, b, *, bounds=None, tol=1e-9, max_iter=10_000):
    """Igual ao simplex original mas retorna tambem o numero de iteracoes."""
    import numpy as np

    if np.any(b < -tol):
        raise ValueError("Instancia inviavel")
    m, n  = A.shape
    total = n + m

    upper   = np.full(total, np.inf)
    at_upper = np.zeros(total, dtype=bool)
    if bounds is not None:
        for j, (_, u) in enumerate(bounds):
            upper[j] = float(u)

    tableau = np.zeros((m + 1, total + 1))
    tableau[:m, :n]      = A
    tableau[:m, n:total] = np.eye(m)
    tableau[:m, -1]      = b.copy()
    tableau[-1, :n]      = -c

    # inicializacao esperta
    if bounds is not None:
        for j in range(n):
            if not np.isfinite(upper[j]) or upper[j] <= tol:
                continue
            if tableau[-1, j] >= -tol:
                continue
            if np.any(A[:, j] > tol):
                continue
            tableau[:, -1]  -= upper[j] * tableau[:, j]
            tableau[:,  j]  *= -1
            at_upper[j] = True

    it = 0
    while True:
        it += 1
        if it > max_iter:
            raise RuntimeError("max_iter atingido")

        obj_row  = tableau[-1, :-1]
        neg_cols = np.where(obj_row < -tol)[0]
        if len(neg_cols) == 0:
            break
        entering = int(neg_cols[0])

        col         = tableau[:-1, entering]
        ratios      = np.where(col > tol, tableau[:-1, -1] / col, np.inf)
        bound_ratio = upper[entering]
        min_basic   = float(np.min(ratios))
        min_ratio   = min(min_basic, bound_ratio)

        if np.isinf(min_ratio):
            raise Exception("Problema ilimitado")

        if np.isfinite(bound_ratio) and bound_ratio <= min_basic + tol:
            tableau[:, -1]       -= bound_ratio * tableau[:, entering]
            tableau[:, entering] *= -1
            at_upper[entering]    = not at_upper[entering]
            continue

        candidate_rows = np.where(np.isclose(ratios, min_ratio, atol=tol))[0]
        pivot_row      = int(candidate_rows[0])
        pivot          = tableau[pivot_row, entering]
        tableau[pivot_row, :] /= pivot
        for i in range(m + 1):
            if i != pivot_row:
                tableau[i, :] -= tableau[i, entering] * tableau[pivot_row, :]

    x = np.zeros(n)
    for j in range(n):
        col = tableau[:-1, j]
        nz  = np.where(np.abs(col) > tol)[0]
        if len(nz) == 1 and np.abs(col[nz[0]] - 1.0) < 10 * tol:
            val  = max(0.0, tableau[nz[0], -1])
            x[j] = (upper[j] - val) if at_upper[j] else val
        elif at_upper[j]:
            x[j] = upper[j]

    return x, tableau[-1, -1], it - 1   # descontamos a iteracao do break


# ─────────────────────────────────────────────────────────────────────────────
# Bottom-up instrumentado — devolve (out, pd_media, n_cortes)
# ─────────────────────────────────────────────────────────────────────────────
def bottomup_instrumented(df, x, l_min, pd_ref):
    """Reproduz o pós-processamento bottom-up contando o número de cortes.

    Replica a lógica de ``postprocess`` (piso de limite, clamp na capacidade,
    arredondamento em múltiplos de 50) e, em seguida, aplica o corte bottom-up
    de PD: enquanto a PD média da carteira ofertada exceder ``pd_ref``, zera o
    limite do cliente de maior PD, contando cada corte. Serve para medir
    empiricamente quantas remoções o controle de risco demanda em função de N.

    Args:
        df (pandas.DataFrame): Base pré-processada com colunas ``C``, ``PD``.
        x (numpy.ndarray): Limites ótimos (L*) retornados pelo solver.
        l_min (float): Limite mínimo aceitável; abaixo dele o limite vira 0.
        pd_ref (float): PD média máxima tolerada na carteira ofertada.

    Returns:
        tuple[pandas.DataFrame, float, int]: DataFrame com ``L_star`` ajustado,
        a PD média final e o número de cortes bottom-up executados.
    """
    out = df.copy()
    out["L_star"] = x

    out.loc[(out["L_star"] > 0) & (out["L_star"] < l_min), "L_star"] = 0.0
    out["L_star"] = np.minimum(out["L_star"], out["C"].astype(float))

    step = 50.0
    mask    = out["L_star"] >= l_min
    rounded = np.round(out.loc[mask, "L_star"] / step) * step
    rounded_down = np.floor(out.loc[mask, "L_star"] / step) * step
    out.loc[mask, "L_star"] = np.where(
        rounded <= out.loc[mask, "C"], rounded, rounded_down
    )
    out.loc[(out["L_star"] > 0) & (out["L_star"] < l_min), "L_star"] = 0.0

    offered  = out[out["L_star"] >= l_min]
    pd_media = offered["PD"].mean() if not offered.empty else 0.0

    n_cortes = 0
    if pd_media > pd_ref:
        for idx in offered.sort_values("PD", ascending=False).index:
            out.loc[idx, "L_star"] = 0.0
            offered  = out[out["L_star"] >= l_min]
            pd_media = offered["PD"].mean() if not offered.empty else 0.0
            n_cortes += 1
            if pd_media <= pd_ref:
                break

    return out, pd_media, n_cortes


# ─────────────────────────────────────────────────────────────────────────────
# Funcao principal de benchmark
# ─────────────────────────────────────────────────────────────────────────────
def run_benchmark(df_full, tamanhos):
    """Executa o pipeline para vários tamanhos de N e coleta métricas.

    Para cada tamanho ``n``, sorteia uma amostra (seed=42) da base completa,
    roda pré-processamento, montagem do LP, Simplex instrumentado e o
    bottom-up instrumentado, medindo o número de iterações e o tempo total.
    Amostras sem clientes elegíveis ou que levantem exceção são registradas
    com métricas zeradas para não interromper o benchmark.

    Args:
        df_full (pandas.DataFrame): Base de dados real completa.
        tamanhos (list[int]): Tamanhos de amostra N a testar.

    Returns:
        pandas.DataFrame: Uma linha por tamanho com as colunas ``N``,
        ``N_prime`` (clientes elegíveis), ``iter_simplex``, ``iter_bottomup``
        e ``tempo_s``.
    """
    resultados = []

    for n in tamanhos:
        df_slice = df_full.sample(n=n, random_state=42).copy()

        try:
            df_s = preprocess(df_slice, R, U, LGD, T, flag_enabled=False)
            lp   = build_lp(df_s, R, U, LGD, L_MIN, L_MAX, PD_FIN_REF)

            if lp is None or len(df_s) == 0:
                resultados.append(dict(N=n, N_prime=0,
                                       iter_simplex=0, iter_bottomup=0,
                                       tempo_s=0.0))
                continue

            n_prime   = len(df_s)
            max_iter  = n_prime * 3

            t0 = time.perf_counter()
            x, z, iter_simplex = simplex_instrumented(
                lp["c"], lp["A"], lp["b"],
                bounds=lp["bounds"], max_iter=max_iter
            )
            _, _, iter_bottomup = bottomup_instrumented(df_s, x, L_MIN, PD_REF)
            tempo = time.perf_counter() - t0

            resultados.append(dict(
                N=n, N_prime=n_prime,
                iter_simplex=iter_simplex,
                iter_bottomup=iter_bottomup,
                tempo_s=tempo,
            ))
            print(f"  N={n:>7,}  N'={n_prime:>7,}  "
                  f"simplex={iter_simplex:>5}  bottomup={iter_bottomup:>5}  "
                  f"t={tempo:.2f}s")

        except Exception as e:
            print(f"  N={n:>7,}  ERRO: {e}")
            resultados.append(dict(N=n, N_prime=0,
                                   iter_simplex=0, iter_bottomup=0,
                                   tempo_s=0.0))

    return pd.DataFrame(resultados)


# ─────────────────────────────────────────────────────────────────────────────
# Plotagem
# ─────────────────────────────────────────────────────────────────────────────
PALETTE = {
    "simplex":   "#6366f1",   # indigo
    "bottomup":  "#f59e0b",   # amber
    "total":     "#10b981",   # emerald
    "on":        "#94a3b8",   # slate (curva O(N))
    "on2":       "#f43f5e",   # rose  (curva O(N^2))
    "tempo":     "#0ea5e9",   # sky
    "bg":        "#0f172a",   # slate-900
    "grid":      "#1e293b",   # slate-800
    "text":      "#e2e8f0",   # slate-200
    "subtext":   "#94a3b8",   # slate-400
}


def _apply_dark_style(ax, fig):
    """Aplica o tema escuro do projeto a um eixo e figura do matplotlib.

    Padroniza cores de fundo, bordas, ticks, rótulos e grade conforme a
    paleta ``PALETTE``, para que os gráficos gerados tenham aparência
    consistente com o restante do material visual.

    Args:
        ax (matplotlib.axes.Axes): Eixo a ser estilizado.
        fig (matplotlib.figure.Figure): Figura à qual o eixo pertence.

    Returns:
        None: Modifica ``ax`` e ``fig`` no local.
    """
    fig.patch.set_facecolor(PALETTE["bg"])
    ax.set_facecolor(PALETTE["bg"])
    for spine in ax.spines.values():
        spine.set_edgecolor(PALETTE["grid"])
    ax.tick_params(colors=PALETTE["text"], labelsize=10)
    ax.xaxis.label.set_color(PALETTE["text"])
    ax.yaxis.label.set_color(PALETTE["text"])
    ax.title.set_color(PALETTE["text"])
    ax.grid(True, color=PALETTE["grid"], linewidth=0.7, linestyle="--", alpha=0.6)
    ax.set_axisbelow(True)


def plot_complexidade(df, out_path):
    """Gera o gráfico de complexidade empírica vs. teórica e salva em disco.

    Produz uma figura com dois painéis: (1) iterações em escala log-log com
    curvas de referência O(N) e O(N²) normalizadas no menor ponto medido e o
    expoente empírico ajustado por regressão linear no espaço log-log; (2)
    tempo de execução vs. N com ajustes linear e quadrático. Linhas com
    ``N_prime`` igual a zero são descartadas antes de plotar.

    Args:
        df (pandas.DataFrame): Resultados do benchmark (saída de
            ``run_benchmark``).
        out_path (str | pathlib.Path): Caminho de saída do PNG.

    Returns:
        None: Salva o gráfico em ``out_path``; não há retorno. Se não houver
        dados suficientes, apenas registra a ausência e retorna.
    """
    df = df[df["N_prime"] > 0].copy()
    if df.empty:
        print("Sem dados suficientes para plotar.")
        return

    Np  = df["N_prime"].values
    its = df["iter_simplex"].values + df["iter_bottomup"].values

    # curvas teoricas normalizadas para comecar no mesmo ponto do dado real
    Np_ref   = Np.min()
    its_ref  = its[Np == Np.min()].mean() if its[Np == Np.min()].size else 1

    scale_n  = its_ref / Np_ref if Np_ref > 0 else 1
    scale_n2 = its_ref / (Np_ref ** 2) if Np_ref > 0 else 1

    Np_curve = np.geomspace(Np.min(), Np.max(), 300)
    curve_n  = scale_n  * Np_curve
    curve_n2 = scale_n2 * Np_curve ** 2

    # ── figura com 2 paineis ─────────────────────────────────────────────────
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    fig.patch.set_facecolor(PALETTE["bg"])
    fig.suptitle(
        "Complexidade Empírica vs. Teórica — Algoritmo de Otimização de Crédito",
        color=PALETTE["text"], fontsize=14, fontweight="bold", y=1.01
    )

    # ── Painel 1: iteracoes em escala log-log ────────────────────────────────
    ax = ax1
    _apply_dark_style(ax, fig)

    ax.scatter(df["N_prime"], df["iter_simplex"],
               color=PALETTE["simplex"], s=70, zorder=5,
               label="Iterações Simplex (empírico)", alpha=0.95)
    ax.scatter(df["N_prime"], df["iter_bottomup"].clip(lower=0.5),
               color=PALETTE["bottomup"], s=70, zorder=5, marker="^",
               label="Cortes bottom-up (empírico)", alpha=0.85)

    ax.plot(Np_curve, curve_n,
            color=PALETTE["on"],  linewidth=2.0, linestyle="--",
            label="Referência O(N)  — caso médio", alpha=0.85)
    ax.plot(Np_curve, curve_n2,
            color=PALETTE["on2"], linewidth=2.0, linestyle=":",
            label="Referência O(N²) — pior caso", alpha=0.85)

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("N' — clientes elegíveis (escala log)", fontsize=11)
    ax.set_ylabel("Número de iterações / cortes (escala log)", fontsize=11)
    ax.set_title("Iterações por tamanho de entrada  [escala log-log]", fontsize=12, pad=10)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

    # faixa sombreada entre O(N) e O(N^2)
    ax.fill_between(Np_curve, curve_n, curve_n2,
                    alpha=0.07, color=PALETTE["on2"], label="Envelope O(N)–O(N²)")

    # calcular inclinacao empirica no log-log (expoente real)
    if len(Np) >= 2:
        log_np  = np.log(Np)
        log_its = np.log(df["iter_simplex"].values.clip(1))
        exp_fit = np.polyfit(log_np, log_its, deg=1)
        exp_val = exp_fit[0]
        ax.text(0.04, 0.97,
                f"Expoente empírico (Simplex): {exp_val:.2f}\n"
                f"O(N¹) = linear  |  O(N²) = quadrático",
                transform=ax.transAxes,
                color=PALETTE["text"], fontsize=8.5, va="top",
                bbox=dict(facecolor=PALETTE["grid"], edgecolor="none",
                          alpha=0.75, pad=4))

    ax.legend(fontsize=9, facecolor=PALETTE["grid"],
              edgecolor=PALETTE["grid"], labelcolor=PALETTE["text"],
              loc="lower right")

    # ── Painel 2: tempo de execucao ──────────────────────────────────────────
    ax = ax2
    _apply_dark_style(ax, fig)

    ax.scatter(df["N_prime"], df["tempo_s"],
               color=PALETTE["tempo"], s=60, zorder=5,
               label="Tempo total medido", alpha=0.9)

    Np_fit = np.linspace(df["N_prime"].min(), df["N_prime"].max(), 300)

    # regressao linear (caso medio)
    if len(df) >= 2:
        coef1 = np.polyfit(df["N_prime"], df["tempo_s"], deg=1)
        ax.plot(Np_fit, np.polyval(coef1, Np_fit),
                color=PALETTE["on"], linewidth=1.8, linestyle="--",
                label="Ajuste linear (caso médio)", alpha=0.85)

    # regressao quadratica (pior caso)
    if len(df) >= 3:
        coef2 = np.polyfit(df["N_prime"], df["tempo_s"], deg=2)
        ax.plot(Np_fit, np.polyval(coef2, Np_fit),
                color=PALETTE["on2"], linewidth=1.8, linestyle=":",
                label="Ajuste quadrático (pior caso)", alpha=0.8)

    ax.set_xlabel("N' — clientes elegíveis entregues ao solver", fontsize=11)
    ax.set_ylabel("Tempo de execução (s)", fontsize=11)
    ax.set_title("Tempo de execução por tamanho de entrada", fontsize=12, pad=10)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"{y:.3f}s"))
    ax.legend(fontsize=9, facecolor=PALETTE["grid"],
              edgecolor=PALETTE["grid"], labelcolor=PALETTE["text"])

    fig.text(
        0.5, -0.03,
        "Nota: cada ponto usa uma amostra aleatória (seed=42) da base amostra.parquet  (N=129.024 registros).\n"
        "N' é o número de clientes que sobrevivem ao pré-processamento e chegam ao solver.",
        ha="center", color=PALETTE["subtext"], fontsize=8.5
    )

    fig.tight_layout(pad=2.5)
    fig.savefig(out_path, dpi=160, bbox_inches="tight",
                facecolor=PALETTE["bg"])
    print(f"\nGrafico salvo em: {out_path}")


# ─────────────────────────────────────────────────────────────────────────────
# Entrypoint
# ─────────────────────────────────────────────────────────────────────────────
def main():
    """Ponto de entrada do benchmark de complexidade via linha de comando.

    Lê os argumentos (``--data``, ``--out``, ``--pontos``), carrega a base
    (.parquet ou .csv), distribui os tamanhos de N em escala logarítmica até
    o total de registros, executa o benchmark e salva o gráfico e o CSV de
    dados brutos resultantes.

    Returns:
        None: Escreve os artefatos em disco e imprime o progresso no stdout.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data",
        default="../../amostra.parquet",
        help="Caminho para o arquivo .parquet ou .csv da base real",
    )
    parser.add_argument(
        "--out",
        default="../../artefatos/matematica/grafico_complexidade.png",
        help="Caminho de saida do grafico (.png)",
    )
    parser.add_argument(
        "--pontos",
        type=int,
        default=12,
        help="Numero de tamanhos de N a testar (distribuidos em escala log)",
    )
    args = parser.parse_args()

    print(f"Carregando base: {args.data}")
    path = Path(args.data)
    if path.suffix in {".parquet", ".pq"}:
        df_full = pd.read_parquet(path)
    else:
        df_full = pd.read_csv(path)

    N_max = len(df_full)
    print(f"Base carregada: {N_max:,} registros")

    # Tamanhos distribuidos em escala logaritmica de 500 ate N_max
    N_min    = min(500, N_max)
    tamanhos = np.unique(
        np.round(np.logspace(np.log10(N_min), np.log10(N_max), args.pontos)).astype(int)
    ).tolist()
    # garante que N_max esta incluido
    if tamanhos[-1] != N_max:
        tamanhos.append(N_max)

    print(f"\nTamanhos a testar: {tamanhos}\n")
    df_res = run_benchmark(df_full, tamanhos)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plot_complexidade(df_res, out_path)

    csv_path = out_path.with_suffix(".csv")
    df_res.to_csv(csv_path, index=False)
    print(f"Dados brutos salvos em: {csv_path}")


if __name__ == "__main__":
    main()
