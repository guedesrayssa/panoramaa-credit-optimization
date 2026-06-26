"""
Comparação: Algoritmo vs. Banco PAN
====================================
Cruza o CSV de resultados do algoritmo com a base original do PAN
e gera um relatório com métricas de concordância e diferenças.

Uso:
    python comparar_resultados.py
    python comparar_resultados.py --resultado resultado_simplex.csv
    python comparar_resultados.py --resultado resultado_ortools.csv --base ../base_ref_M1_v2.parquet

Colunas relevantes do parquet:
    flag_contrato   → 1 = cliente contratou (banco aprovou), 0 = não
    flag_ativacao   → 1 = cliente ativou o produto
    limite_ofertado → limite que o banco pré-aprovou para oferecer
    over30mob3      → inadimplência 30+ dias em 3 meses
"""

import argparse
import sys
import io
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Configura backend headless para evitar erros no terminal
import matplotlib.pyplot as plt
import seaborn as sns

# Força UTF-8 no terminal Windows (evita UnicodeEncodeError com cp1252)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")



# ---------------------------------------------------------------------------
# Helpers de formatação
# ---------------------------------------------------------------------------

def fmt_brl(valor):
    """Formata um valor numérico como moeda brasileira (Real).

    Aplica o padrão pt-BR de separadores (ponto para milhar, vírgula para
    decimal) ao prefixo 'R$ '. Trata valores ausentes retornando 'N/A'.

    Args:
        valor: Valor numérico a formatar (pode ser NaN).

    Returns:
        str: Valor formatado como 'R$ 1.234,56', ou 'N/A' se for NaN.
    """
    if pd.isna(valor):
        return "N/A"
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(valor):
    """Formata uma fração como percentual com uma casa decimal.

    Multiplica o valor por 100 e adiciona o símbolo de porcentagem. Trata
    valores ausentes retornando 'N/A'.

    Args:
        valor: Fração a formatar (ex: 0.15 vira '15.0%'); pode ser NaN.

    Returns:
        str: Valor formatado como '15.0%', ou 'N/A' se for NaN.
    """
    if pd.isna(valor):
        return "N/A"
    return f"{valor * 100:.1f}%"



# ---------------------------------------------------------------------------
# Carregamento e cruzamento
# ---------------------------------------------------------------------------

def carregar_e_cruzar(path_resultado: str, path_base: str) -> pd.DataFrame:
    """Carrega e cruza o resultado do algoritmo com a base original do PAN.

    Lê o CSV de saída do otimizador (Simplex ou OR-Tools), normaliza o
    limite formatado 'L_star' para float, carrega as colunas relevantes do
    parquet do PAN e faz o merge por 'token'. Em seguida deriva as decisões
    booleanas de cada decisor (algoritmo aprovou, PAN ofertou, PAN contratou)
    e calcula as métricas financeiras esperadas (receita, perda e lucro) para
    o algoritmo e para o PAN usando o modelo de margem padrão.

    Args:
        path_resultado (str): Caminho do CSV gerado pelo algoritmo.
        path_base (str): Caminho do parquet original do PAN (base_ref_M1_v2).

    Returns:
        pd.DataFrame: DataFrame cruzado com colunas do algoritmo e do PAN,
        flags de decisão e métricas financeiras esperadas por cliente.
    """
    print(f"\n[1/3] Carregando resultado do algoritmo: {path_resultado}")
    df_alg = pd.read_csv(path_resultado)

    # Normaliza coluna L_star: remove 'R$ ', pontos e vírgulas → float
    df_alg["L_star_num"] = (
        df_alg["L_star"]
        .str.replace("R\\$\\s*", "", regex=True)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

    print(f"[2/3] Carregando base original do PAN: {path_base}")
    # Colunas reais do parquet base_ref_M1_v2
    cols = [
        "token",
        "flag_contrato",        # 1 = banco aprovou/cliente contratou
        "flag_ativacao",        # 1 = cliente ativou o produto
        "limite_ofertado",      # limite pré-aprovado que o banco ofereceu
        "pd_produto",           # PD bruta (antes da recalibração)
        "capacidade_pagamento", # capacidade de pagamento original
        "over30mob3",           # inadimplência
    ]
    df_pan = pd.read_parquet(path_base, columns=cols)

    print("[3/3] Cruzando por token...")
    df = df_alg.merge(
        df_pan.rename(columns={
            "flag_contrato":        "pan_contratou",
            "flag_ativacao":        "pan_ativou",
            "limite_ofertado":      "pan_limite_ofertado",
            "pd_produto":           "pan_pd_produto",
            "capacidade_pagamento": "pan_cap",
            "over30mob3":           "pan_over30",
        }),
        on="token",
        how="left",
    )

    # Decisão do algoritmo como booleano
    df["alg_aprovado"] = df["status"] == "ACEITO"
    # Decisão de Aprovação do PAN: ofereceu limite > 0
    df["pan_ofertou"] = df["pan_limite_ofertado"].fillna(0) > 0
    # Decisão do PAN (antiga/simplificada para compatibilidade): contratou = aprovado
    df["pan_aprovado"] = df["pan_contratou"].fillna(0).astype(int) == 1
    # Contratação real como booleano
    df["pan_contratou_bool"] = df["pan_contratou"].fillna(0).astype(int) == 1

    # Parâmetros padrão do modelo financeiro
    T = 12
    r = 0.0175
    u = 0.75
    lgd = 0.80

    df["receita_factor"] = T * r * u  # 0.1575
    df["perda_factor"] = df["PD"] * lgd

    # Finanças Esperadas (Algoritmo)
    df["alg_receita"] = np.where(df["alg_aprovado"], df["p"] * df["L_star_num"] * df["receita_factor"], 0.0)
    df["alg_perda"] = np.where(df["alg_aprovado"], df["p"] * df["L_star_num"] * df["perda_factor"], 0.0)
    df["alg_lucro"] = df["alg_receita"] - df["alg_perda"]

    # Finanças Esperadas (Banco PAN)
    df["pan_receita"] = np.where(df["pan_ofertou"], df["p"] * df["pan_limite_ofertado"] * df["receita_factor"], 0.0)
    df["pan_perda"] = np.where(df["pan_ofertou"], df["p"] * df["pan_limite_ofertado"] * df["perda_factor"], 0.0)
    df["pan_lucro"] = df["pan_receita"] - df["pan_perda"]

    return df


# ---------------------------------------------------------------------------
# Relatório
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Geração de Gráficos
# ---------------------------------------------------------------------------

def gerar_graficos(df: pd.DataFrame):
    """Gera e salva os gráficos comparativos entre algoritmo e Banco PAN.

    Produz três visualizações em PNG a partir do DataFrame cruzado:
    1. Barras de eficiência financeira (receita, perda e lucro esperados);
    2. Linha do limite médio concedido por faixa de risco (PD);
    3. Heatmap 2x2 de concordância das decisões de crédito.
    Os arquivos são gravados no diretório de trabalho atual.

    Args:
        df (pd.DataFrame): DataFrame cruzado retornado por carregar_e_cruzar,
            contendo as flags de decisão e as métricas financeiras.

    Returns:
        None: Os gráficos são persistidos em disco como efeito colateral.
    """
    print("\n[Gráficos] Gerando visualizações comparativas de alto impacto...")
    # Configurações de estilo
    sns.set_theme(style="whitegrid")
    
    # 1. Comparação de Eficiência Financeira (Receita, Perda, Lucro Esperados)
    plt.figure(figsize=(10, 6))
    
    # Prepara os dados para o gráfico de barras
    alg_rec = df["alg_receita"].sum()
    alg_per = df["alg_perda"].sum()
    alg_luc = df["alg_lucro"].sum()
    
    pan_rec = df["pan_receita"].sum()
    pan_per = df["pan_perda"].sum()
    pan_luc = df["pan_lucro"].sum()
    
    data_fin = {
        "Métrica Financeira": ["Receita Esperada", "Perda Esperada (EL)", "Lucro Líquido Esperado"] * 2,
        "Valor (R$)": [alg_rec, alg_per, alg_luc, pan_rec, pan_per, pan_luc],
        "Decisor": ["Algoritmo"] * 3 + ["Banco PAN"] * 3
    }
    df_fin = pd.DataFrame(data_fin)
    
    ax1 = sns.barplot(data=df_fin, x="Métrica Financeira", y="Valor (R$)", hue="Decisor", palette=["dodgerblue", "orange"])
    
    # Adiciona rótulos com os valores formatados no topo das barras
    for p in ax1.patches:
        height = p.get_height()
        if height > 0:
            ax1.annotate(f"R$ {height:,.0f}".replace(",", "X").replace(".", ",").replace("X", "."),
                        (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom', fontsize=10, fontweight='bold', xytext=(0, 5),
                        textcoords='offset points')
            
    plt.title("Eficiência Financeira Modelada: Algoritmo vs. Banco PAN", fontsize=14, fontweight="bold", pad=15)
    plt.ylabel("Valor Acumulado (R$)", fontsize=12)
    plt.xlabel("", fontsize=12)
    plt.ylim(0, max(alg_rec, pan_rec) * 1.15)
    plt.tight_layout()
    plt.savefig("comparacao_eficiencia_financeira.png", dpi=150)
    plt.close()
    print("  -> 'comparacao_eficiencia_financeira.png' salvo com sucesso!")

    # 2. Política de Limites: Limite Médio Concedido por Faixa de Risco (PD)
    bins = [0.0, 0.05, 0.10, 0.15, 0.20, 1.0]
    labels = ["0-5%", "5-10%", "10-15%", "15-20%", ">20%"]
    df["faixa_pd"] = pd.cut(df["PD"], bins=bins, labels=labels, include_lowest=True)
    
    lim_medios = []
    for fx in labels:
        df_fx = df[df["faixa_pd"] == fx]
        # Algoritmo
        df_alg_ap = df_fx[df_fx["alg_aprovado"]]
        alg_mean = df_alg_ap["L_star_num"].mean() if len(df_alg_ap) > 0 else 0.0
        # Banco PAN
        df_pan_ap = df_fx[df_fx["pan_ofertou"]]
        pan_mean = df_pan_ap["pan_limite_ofertado"].mean() if len(df_pan_ap) > 0 else 0.0
        
        lim_medios.append({"Faixa Risco (PD)": fx, "Algoritmo": alg_mean, "Banco PAN": pan_mean})
        
    df_lim = pd.DataFrame(lim_medios)
    df_lim_melted = df_lim.melt(id_vars="Faixa Risco (PD)", var_name="Decisor", value_name="Limite Médio Concedido (R$)")
    
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=df_lim_melted, x="Faixa Risco (PD)", y="Limite Médio Concedido (R$)", hue="Decisor", 
                 style="Decisor", markers=True, markersize=10, linewidth=2.5, palette=["dodgerblue", "orange"])
    
    plt.title("Política de Concessão: Limite Médio por Faixa de Risco (PD)", fontsize=14, fontweight="bold", pad=15)
    plt.xlabel("Faixa de Risco (PD Calibrada)", fontsize=12)
    plt.ylabel("Limite Médio Ofertado (R$)", fontsize=12)
    plt.tight_layout()
    plt.savefig("comparacao_politica_limites.png", dpi=150)
    plt.close()
    print("  -> 'comparacao_politica_limites.png' salvo com sucesso!")

    # 3. Heatmap da Matriz de Decisão
    # Cria uma matriz 2x2 de cruzamento
    ambos_ap        = int((df["alg_aprovado"] & df["pan_ofertou"]).sum())
    alg_ap_pan_rec  = int((df["alg_aprovado"] & ~df["pan_ofertou"]).sum())
    alg_rec_pan_ap  = int((~df["alg_aprovado"] & df["pan_ofertou"]).sum())
    ambos_rec       = int((~df["alg_aprovado"] & ~df["pan_ofertou"]).sum())
    
    matrix_data = np.array([[ambos_ap, alg_ap_pan_rec], [alg_rec_pan_ap, ambos_rec]])
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(matrix_data, annot=True, fmt="d", cmap="Blues", cbar=False,
                xticklabels=["PAN Aprovou", "PAN Recusou"],
                yticklabels=["Algoritmo Aprovou", "Algoritmo Recusou"],
                annot_kws={"size": 14, "weight": "bold"})
    
    plt.title("Mapa de Concordância das Decisões de Crédito (Clientes)", fontsize=14, fontweight="bold", pad=15)
    plt.tight_layout()
    plt.savefig("comparacao_heatmap_decisoes.png", dpi=150)
    plt.close()
    print("  -> 'comparacao_heatmap_decisoes.png' salvo com sucesso!")


# ---------------------------------------------------------------------------
# Relatório
# ---------------------------------------------------------------------------

def imprimir_relatorio(df: pd.DataFrame, solver: str):
    """Imprime o relatório comparativo textual entre algoritmo e Banco PAN.

    Calcula e exibe no terminal as seções de concordância de oferta e de
    contratação efetiva (matrizes 2x2), inadimplência real observada
    (over30mob3), comparativo de volume e diferença de limites, retorno
    financeiro esperado modelado e o detalhamento de decisões por faixa de
    risco (PD).

    Args:
        df (pd.DataFrame): DataFrame cruzado retornado por carregar_e_cruzar.
        solver (str): Nome do solver usado, exibido no título do relatório.

    Returns:
        pd.DataFrame: O mesmo DataFrame recebido, acrescido da coluna
        auxiliar 'faixa_pd' usada no detalhamento por faixa de risco.
    """
    total = len(df)
    
    # Decisões de Oferta (Crédito)
    alg_ap = int(df["alg_aprovado"].sum())
    pan_of = int(df["pan_ofertou"].sum())
    
    # Concordância Oferta
    ambos_of        = int((df["alg_aprovado"] & df["pan_ofertou"]).sum())
    ambos_rec_of    = int((~df["alg_aprovado"] & ~df["pan_ofertou"]).sum())
    alg_of_pan_rec  = int((df["alg_aprovado"] & ~df["pan_ofertou"]).sum())
    alg_rec_pan_of  = int((~df["alg_aprovado"] & df["pan_ofertou"]).sum())
    concordancia_of = (ambos_of + ambos_rec_of) / total if total > 0 else 0.0

    # Decisões de Contratação Real
    pan_ct = int(df["pan_contratou_bool"].sum())
    ambos_ct        = int((df["alg_aprovado"] & df["pan_contratou_bool"]).sum())
    ambos_rec_ct    = int((~df["alg_aprovado"] & ~df["pan_contratou_bool"]).sum())
    alg_ap_pan_nct  = int((df["alg_aprovado"] & ~df["pan_contratou_bool"]).sum())
    alg_rec_pan_ct  = int((~df["alg_aprovado"] & df["pan_contratou_bool"]).sum())
    concordancia_ct = (ambos_ct + ambos_rec_ct) / total if total > 0 else 0.0

    # Diferença de limite para os que ambos ofertaram
    mask_ambos = df["alg_aprovado"] & df["pan_ofertou"]
    if mask_ambos.sum() > 0:
        df_ambos     = df[mask_ambos].copy()
        df_ambos["diff"] = df_ambos["L_star_num"] - df_ambos["pan_limite_ofertado"]
        diff_media   = df_ambos["diff"].mean()
        diff_mediana = df_ambos["diff"].median()
        vol_alg      = df_ambos["L_star_num"].sum()
        vol_pan      = df_ambos["pan_limite_ofertado"].sum()
    else:
        diff_media = diff_mediana = vol_alg = vol_pan = float("nan")

    # Volume total da carteira ofertada
    vol_total_alg = df.loc[df["alg_aprovado"], "L_star_num"].sum()
    vol_total_pan = df.loc[df["pan_ofertou"], "pan_limite_ofertado"].sum()

    # Inadimplência Real (over30mob3)
    # Nota: só observamos inadimplência para quem de fato contratou (pan_contratou_bool == 1)
    df_ct = df[df["pan_contratou_bool"]].copy()
    total_inad_pan = int((df_ct["pan_over30"] == 1).sum())
    tx_inad_pan = df_ct["pan_over30"].mean() if len(df_ct) > 0 else 0.0
    
    # Clientes aprovados pelo algoritmo que de fato contrataram no PAN
    df_alg_ct = df[df["alg_aprovado"] & df["pan_contratou_bool"]].copy()
    total_inad_alg = int((df_alg_ct["pan_over30"] == 1).sum())
    tx_inad_alg = df_alg_ct["pan_over30"].mean() if len(df_alg_ct) > 0 else 0.0
    
    # Inadimplência evitada pelo Algoritmo (PAN contratou e ficou inadimplente, mas Algoritmo rejeitou)
    inad_evitada = int((~df["alg_aprovado"] & df["pan_contratou_bool"] & (df["pan_over30"] == 1)).sum())

    # Métricas Financeiras Modeladas (Esperadas)
    alg_rec_total = df["alg_receita"].sum()
    alg_per_total = df["alg_perda"].sum()
    alg_luc_total = df["alg_lucro"].sum()
    
    pan_rec_total = df["pan_receita"].sum()
    pan_per_total = df["pan_perda"].sum()
    pan_luc_total = df["pan_lucro"].sum()

    # Faixas de PD do Produto
    bins = [0.0, 0.05, 0.10, 0.15, 0.20, 1.0]
    labels = ["0-5%", "5-10%", "10-15%", "15-20%", ">20%"]
    df["faixa_pd"] = pd.cut(df["PD"], bins=bins, labels=labels, include_lowest=True)
    
    # Linha separadora
    sep = "=" * 68
    
    print(f"\n{sep}")
    print(f"  RELATÓRIO COMPARATIVO: ALGORITMO ({solver.upper()}) vs. BANCO PAN")
    print(sep)

    print(f"\n{'1. VISÃO GERAL DE APROVAÇÃO (OFERTA DE CRÉDITO)':^68}")
    print(f"  Clientes analisados:            {total:>10,}")
    print(f"  PAN aprovou/ofereceu limite:    {pan_of:>10,}  ({fmt_pct(pan_of/total if total > 0 else 0)})")
    print(f"  Algoritmo aprovou limite:       {alg_ap:>10,}  ({fmt_pct(alg_ap/total if total > 0 else 0)})")
    print(f"  Concordância de decisões:       {fmt_pct(concordancia_of):>10}")
    print(f"  +-------------------------------------------------------+")
    print(f"  |                 |   PAN OFERTOU   |   PAN RECUSOU    |")
    print(f"  +-------------------------------------------------------+")
    print(f"  |  ALG APROVOU   |   {ambos_of:>8,}      |   {alg_of_pan_rec:>8,}       |")
    print(f"  |  ALG RECUSOU   |   {alg_rec_pan_of:>8,}      |   {ambos_rec_of:>8,}       |")
    print(f"  +-------------------------------------------------------+")
    print(f"  ✅ Ambos aprovaram/ofereceram:           {ambos_of:>8,}")
    print(f"  ✅ Ambos recusaram:                      {ambos_rec_of:>8,}")
    print(f"  🔵 Alg. aprovou, mas PAN não:            {alg_of_pan_rec:>8,}  (novas oportunidades)")
    print(f"  🔴 PAN aprovou, mas alg. não:            {alg_rec_pan_of:>8,}  (cortes de risco)")

    print(f"\n{'2. COMPARAÇÃO DE CONTRATAÇÃO EFETIVA':^68}")
    print(f"  Clientes que contrataram no PAN: {pan_ct:>10,}  ({fmt_pct(pan_ct/total if total > 0 else 0)})")
    print(f"  Aprovados pelo Alg. e Contratados:{ambos_ct:>10,}  ({fmt_pct(ambos_ct/total if total > 0 else 0)})")
    print(f"  +-------------------------------------------------------+")
    print(f"  |                 |  PAN CONTRATOU  | PAN NÃO CONTRATOU|")
    print(f"  +-------------------------------------------------------+")
    print(f"  |  ALG APROVOU   |   {ambos_ct:>8,}      |   {alg_ap_pan_nct:>8,}       |")
    print(f"  |  ALG RECUSOU   |   {alg_rec_pan_ct:>8,}      |   {ambos_rec_ct:>8,}       |")
    print(f"  +-------------------------------------------------------+")
    print(f"  🔵 Alg. aprovou, mas PAN não contratou:  {alg_ap_pan_nct:>8,}")
    print(f"  🔴 PAN contratou, mas alg. recusou:      {alg_rec_pan_ct:>8,}  (evitou contratação)")

    print(f"\n{'3. RISCO E INADIMPLÊNCIA REAL (OVER30MOB3)':^68}")
    print(f"  Clientes inadimplentes reais no PAN:     {total_inad_pan:>8}  (Tx: {fmt_pct(tx_inad_pan)})")
    print(f"  Clientes inadimplentes no Algoritmo:     {total_inad_alg:>8}  (Tx: {fmt_pct(tx_inad_alg)})")
    if pd.notna(tx_inad_pan) and tx_inad_pan > 0 and pd.notna(tx_inad_alg):
        red_inad = (tx_inad_pan - tx_inad_alg) / tx_inad_pan
        print(f"  Redução na taxa de inadimplência real:  {fmt_pct(red_inad):>8}  (Relativo)")
    print(f"  🛡️ Inadimplência evitada pelo Algoritmo: {inad_evitada:>8}  (Clientes maus não aprovados)")

    print(f"\n{'4. COMPARATIVO DE LIMITES (R$)':^68}")
    print(f"  Volume Total Ofertado (Algoritmo):      {fmt_brl(vol_total_alg):>15}")
    print(f"  Volume Total Ofertado (Banco PAN):      {fmt_brl(vol_total_pan):>15}")
    dif_vol = vol_total_alg - vol_total_pan
    sinal_vol = "+" if dif_vol >= 0 else ""
    print(f"  Diferença de Volume total:              {sinal_vol}{fmt_brl(dif_vol):>14}")
    
    if not np.isnan(diff_media):
        print(f"  --- Apenas nos clientes aprovados por ambos ---")
        print(f"  Diferença Média (Algoritmo - PAN):      {fmt_brl(diff_media):>15}")
        print(f"  Diferença Mediana (Algoritmo - PAN):    {fmt_brl(diff_mediana):>15}")

    print(f"\n{'5. RETORNO FINANCEIRO ESPERADO (MODELADO)':^68}")
    print(f"  Portfólio               |    Algoritmo    |    Banco PAN    |   Diferença   ")
    print(f"  ------------------------+-----------------+-----------------+---------------")
    print(f"  Receita Esperada:       | {fmt_brl(alg_rec_total):>15} | {fmt_brl(pan_rec_total):>15} | {fmt_brl(alg_rec_total - pan_rec_total):>13}")
    print(f"  Perda Esperada (EL):    | {fmt_brl(alg_per_total):>15} | {fmt_brl(pan_per_total):>15} | {fmt_brl(alg_per_total - pan_per_total):>13}")
    print(f"  ------------------------+-----------------+-----------------+---------------")
    print(f"  LUCRO ESPERADO LÍQUIDO: | {fmt_brl(alg_luc_total):>15} | {fmt_brl(pan_luc_total):>15} | {fmt_brl(alg_luc_total - pan_luc_total):>13}")
    
    if pan_luc_total > 0:
        aumento_lucro = (alg_luc_total - pan_luc_total) / pan_luc_total
        print(f"  Ganho de Lucratividade Esperada:        {fmt_pct(aumento_lucro):>15}")

    print(f"\n{'6. DETALHAMENTO DE DECISÕES POR FAIXA DE RISCO (PD)':^68}")
    print(f"  Faixa PD   | Clientes | Aprov. Algoritmo | Aprov. Banco PAN | Inad. Reais")
    print(f"  -----------+----------+------------------+------------------+------------")
    for label in labels:
        df_fx = df[df["faixa_pd"] == label]
        n_fx = len(df_fx)
        if n_fx > 0:
            ap_alg_fx = df_fx["alg_aprovado"].sum() / n_fx
            ap_pan_fx = df_fx["pan_ofertou"].sum() / n_fx
            inad_fx = int((df_fx["pan_contratou_bool"] & (df_fx["pan_over30"] == 1)).sum())
            print(f"  {label:<10} | {n_fx:>8,} | {fmt_pct(ap_alg_fx):>16} | {fmt_pct(ap_pan_fx):>16} | {inad_fx:>10,}")
        else:
            print(f"  {label:<10} | {0:>8} | {fmt_pct(0):>16} | {fmt_pct(0):>16} | {0:>10}")
            
    print(f"\n{sep}\n")
    return df


# ---------------------------------------------------------------------------
# Exportação detalhada
# ---------------------------------------------------------------------------

def exportar_detalhado(df: pd.DataFrame, path_saida: str):
    """Exporta um CSV detalhado cliente a cliente com a comparação.

    Seleciona e renomeia as colunas mais relevantes (PD, limites, status,
    contratação, inadimplência e métricas financeiras de ambos os decisores)
    e acrescenta uma coluna textual de concordância de oferta (ambos
    aprovaram, ambos recusaram, só algoritmo ou só PAN). Grava o resultado em
    disco no caminho informado.

    Args:
        df (pd.DataFrame): DataFrame cruzado retornado por carregar_e_cruzar.
        path_saida (str): Caminho do CSV de saída a ser gravado.

    Returns:
        None: O arquivo CSV é gravado em disco como efeito colateral.
    """
    df_out = df[[
        "token", "PD", "pan_pd_produto",
        "L_star_num",    "status",
        "pan_limite_ofertado", "pan_contratou", "pan_ativou", "pan_over30",
        "alg_receita", "alg_perda", "alg_lucro",
        "pan_receita", "pan_perda", "pan_lucro"
    ]].rename(columns={
        "L_star_num":          "algoritmo_limite",
        "status":              "algoritmo_status",
        "pan_pd_produto":      "pd_bruta_pan",
        "pan_limite_ofertado": "limite_ofertado_pan",
        "pan_contratou":       "pan_contratou",
        "pan_ativou":          "pan_ativou",
        "pan_over30":          "pan_over30mob3",
    }).copy()

    # Colunas de concordância legíveis
    alg_ap = df_out["algoritmo_status"] == "ACEITO"
    pan_of = df_out["limite_ofertado_pan"].fillna(0) > 0

    df_out["concordancia_oferta"] = "—"
    df_out.loc[ alg_ap &  pan_of, "concordancia_oferta"] = "AMBOS APROVARAM"
    df_out.loc[~alg_ap & ~pan_of, "concordancia_oferta"] = "AMBOS RECUSARAM"
    df_out.loc[ alg_ap & ~pan_of, "concordancia_oferta"] = "SO ALGORITMO APROVOU"
    df_out.loc[~alg_ap &  pan_of, "concordancia_oferta"] = "SO PAN APROVOU"

    df_out.to_csv(path_saida, index=False)
    print(f"Arquivo detalhado exportado para: {path_saida}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    """Orquestra a comparação completa entre algoritmo e Banco PAN via CLI.

    Lê os argumentos de linha de comando (resultado, base, saída, solver e
    geração de gráficos), carrega e cruza os dados, imprime o relatório,
    opcionalmente gera os gráficos e exporta o CSV detalhado.

    Returns:
        None: Atua por efeitos colaterais (impressão e gravação de arquivos).
    """
    parser = argparse.ArgumentParser(description="Compara resultado do algoritmo com o Banco PAN")
    parser.add_argument("--resultado", default="resultados_otimizacao.csv",
                        help="CSV gerado pelo algoritmo (padrão: resultados_otimizacao.csv)")
    parser.add_argument("--base", default="../base_ref_M1_v2.parquet",
                        help="Arquivo .parquet original (padrão: ../base_ref_M1_v2.parquet)")
    parser.add_argument("--saida", default="comparacao_pan.csv",
                        help="CSV de saída com detalhamento (padrão: comparacao_pan.csv)")
    parser.add_argument("--solver", default="bounded_simplex",
                        help="Nome do solver para o relatório")
    parser.add_argument("--plots", action="store_true", default=True,
                        help="Gera gráficos comparativos em PNG")
    parser.add_argument("--no-plots", action="store_false", dest="plots",
                        help="Desabilita a geração de gráficos")
    args = parser.parse_args()

    df = carregar_e_cruzar(args.resultado, args.base)
    imprimir_relatorio(df, args.solver)
    
    if args.plots:
        gerar_graficos(df)
        
    exportar_detalhado(df, args.saida)


if __name__ == "__main__":
    main()
