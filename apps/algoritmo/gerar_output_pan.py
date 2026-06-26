"""
Gerador de Output: Banco PAN
=============================
Lê a base original do PAN e gera um arquivo CSV no exato formato
de saída do otimizador (resultados_otimizacao.csv), usando os limites
que o Banco PAN de fato escolheu oferecer aos clientes.

Uso:
    python gerar_output_pan.py
    python gerar_output_pan.py --limit 1000 --output resultados_banco_pan.csv
"""

import argparse
import os
import pandas as pd
import numpy as np
from algoritmo.preprocess import preprocess

def fmt_money(value):
    """Formata um valor numérico como moeda brasileira (Real).

    Aplica o padrão pt-BR de separadores (ponto para milhar, vírgula para
    decimal) ao prefixo 'R$ '. Valores ausentes ou nulos são tratados como
    zero.

    Args:
        value: Valor numérico a formatar (pode ser NaN ou None).

    Returns:
        str: Valor formatado como 'R$ 1.234,56', ou 'R$ 0,00' se ausente.
    """
    if pd.isna(value) or value is None:
        return "R$ 0,00"
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def main():
    """Gera o CSV de output do Banco PAN no formato do otimizador via CLI.

    Lê os argumentos de linha de comando (base, limite e saída), carrega a
    base original do PAN, aplica o preprocessamento padrão para alinhar as
    variáveis de risco (PD, p, C e pi_unit) e monta um DataFrame de saída no
    mesmo formato de resultados_otimizacao.csv. O limite usado é o que o PAN
    de fato ofertou (limite_ofertado), e o status ACEITO/RECUSADO deriva de
    esse limite ser maior que zero. Ao final exporta o CSV e imprime um resumo
    com aprovados, recusados, volume e limite médio.

    Returns:
        None: Atua por efeitos colaterais (impressão e gravação de arquivo).
        Retorna antecipadamente sem gerar saída caso a base não seja
        encontrada.
    """
    parser = argparse.ArgumentParser(description="Gera output do Banco PAN formatado como otimizador")
    parser.add_argument("--base", default="../base_ref_M1_v2.parquet",
                        help="Arquivo .parquet original (padrão: ../base_ref_M1_v2.parquet)")
    parser.add_argument("--limit", type=int, default=1000,
                        help="Limite de clientes a analisar (padrão: 1000)")
    parser.add_argument("--output", default="resultados_banco_pan.csv",
                        help="CSV de saída formatado (padrão: resultados_banco_pan.csv)")
    args = parser.parse_args()

    if not os.path.exists(args.base):
        # Tenta no diretório raiz caso esteja rodando de outro lugar
        alt_base = os.path.join("..", args.base)
        if os.path.exists(alt_base):
            args.base = alt_base
        else:
            print(f"Erro: Base original {args.base} não encontrada.")
            return

    print(f"[1/3] Carregando a base original do PAN: {args.base} (primeiros {args.limit} registros)")
    df = pd.read_parquet(args.base)
    if args.limit:
        df = df.head(args.limit)

    print("[2/3] Executando preprocessamento para alinhar variáveis de risco...")
    # Parâmetros padrão do algoritmo financeiro
    r = 0.0175
    u = 0.75
    lgd = 0.80
    T = 12
    
    # Executa o preprocessamento padrão para obter PD, p, C e pi_unit
    df_s = preprocess(df, r, u, lgd, T, flag_enabled=False)

    print("[3/3] Formatando decisões reais do Banco PAN...")
    # Cria o DataFrame de saída mapeando as colunas
    out = pd.DataFrame()
    out["token"] = df_s["token"]
    out["PD"] = df_s["PD"]
    out["p"] = df_s["p"]
    
    # Salva capacidade original
    out["C_num"] = df_s["C"]
    
    # Limite ofertado real do banco PAN
    # Clientes não pré-aprovados pelo banco têm limite_ofertado nulo ou 0
    out["L_star_num"] = df_s["limite_ofertado"].fillna(0.0).astype(float)
    
    # Status e motivo baseados na oferta do Banco PAN
    out["status"] = np.where(out["L_star_num"] > 0, "ACEITO", "RECUSADO")
    out["motivo"] = np.where(
        out["L_star_num"] > 0,
        "Aprovado (Limite Ofertado pelo PAN > 0)",
        "Recusado (Sem limite ofertado pelo PAN)"
    )
    
    out["pi_unit"] = df_s["pi_unit"]
    
    # Formatação de exibição igual ao otimizador
    out["C"] = out["C_num"].apply(fmt_money)
    out["L_star"] = out["L_star_num"].apply(fmt_money)

    # Ordena colunas
    cols = ["token", "PD", "p", "C", "pi_unit", "L_star", "status", "motivo"]
    out_final = out[cols]
    
    out_final.to_csv(args.output, index=False)
    print(f"\nDecisões do Banco PAN exportadas para: {args.output} ({len(out_final)} linhas)")
    
    # Estatísticas rápidas
    aprovados = (out["status"] == "ACEITO").sum()
    volume_total = out["L_star_num"].sum()

    # Valor da função objetivo: lucro líquido esperado = Σ L* · p · π_unit
    z_pan = float((out["L_star_num"] * out["p"] * out["pi_unit"]).sum())

    print("\nResumo das Escolhas do Banco PAN:")
    print(f"  Clientes analisados: {len(out_final)}")
    print(f"  Clientes aprovados:  {aprovados} ({aprovados/len(out_final)*100:.1f}%)")
    print(f"  Clientes recusados:  {len(out_final) - aprovados}")
    print(f"  Volume concedido:    {fmt_money(volume_total)}")
    if aprovados > 0:
        print(f"  Limite médio:        {fmt_money(volume_total / aprovados)}")
    print(f"  Funcao objetivo (z): {fmt_money(z_pan)}  [sum(L* * p * pi_unit)]")
    print("-" * 40)

if __name__ == "__main__":
    main()
