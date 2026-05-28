"""
Desafio de Aprendizagem - Simplex (O Quebra-Cabeça)

OBJETIVO: Retornar a soma dos limites alocados e o lucro esperado (Z) da carteira.

No cenário da prova, você terá acesso à assinatura das funções prontas do seu grupo. 
Abaixo estão as funções que você tem à disposição, assim como os parâmetros que elas exigem e o que retornam:

1. preprocess(df, r, u, lgd, T)
   -> Retorna: O DataFrame pré-processado (df_s)

2. build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)
   -> Retorna: Um dicionário 'lp' com as matrizes do Tableau (lp["c"], lp["A"], lp["b"])
   -> Dica: Se o lp retornar None, significa que ninguém foi aprovado. Retorne 0, 0.

3. simplex(c, A, b)
   -> A função do algoritmo do Simplex. Você deve passar as matrizes geradas no passo 2.
   -> Retorna: A solução do limites (x) e o lucro máximo esperado (z)

4. postprocess(df_s, (x, z), l_min, pd_ref)
   -> Retorna: O DataFrame final com os limites (out), o lucro final (z_final) e a média da PD.
   -> Dica: A coluna com os limites finais no DataFrame 'out' se chama "L_star".

Sua missão é juntar essas 4 peças na função orquestradora abaixo:
"""

import numpy as np
import pandas as pd
from mock_data import load_mock_data
from preprocess import preprocess
from main import build_lp
import algoritmo_simplex as s
from postprocess import postprocess

def resolver_desafio(df, r, u, lgd, T, l_min, l_max, pd_fin_ref, pd_ref):
    """
    IMPLEMENTE A SUA SOLUÇÃO AQUI!
    
    Instruções:
    1. Crie o pipeline de dados chamando as funções na ordem correta.
    2. Encontre a soma de todos os limites concedidos na coluna "L_star".
    3. Retorne uma tupla: (soma_dos_limites, lucro_esperado)
    """
    
    # --- ESCREVA SEU CÓDIGO AQUI ---
    df_s = preprocess(df, r, u, lgd, T)
        
    
    
    # -------------------------------
    
    # Substitua a linha abaixo pelo seu retorno (limite_total, lucro_total)
    return 0.0, 0.0


# ==========================================
# CÓDIGO DE TESTE AUTOMATIZADO (Não altere)
# ==========================================
def test_desafio():
    print("\n" + "="*50)
    print("🚀 Iniciando o Teste de Validação do Desafio...")
    print("="*50)
    
    # Parâmetros padrão do banco
    r, u, lgd, T = 0.0175, 0.75, 0.80, 12
    l_min, l_max, pd_fin_ref, pd_ref = 200, 25_000, 0.02, 0.08
    
    df = load_mock_data()
    
    try:
        limite_total, lucro = resolver_desafio(df, r, u, lgd, T, l_min, l_max, pd_fin_ref, pd_ref)
        
        # O gabarito com mock data
        limite_esperado = 16400.0
        lucro_esperado = 3154.83425
        
        print(f"\nSua função retornou:")
        print(f" -> Soma dos Limites...: R$ {limite_total:,.2f}")
        print(f" -> Lucro Esperado (Z): R$ {lucro:,.2f}\n")
        
        passou_limite = abs(limite_total - limite_esperado) < 0.1
        passou_lucro = abs(lucro - lucro_esperado) < 0.1
        
        if passou_limite and passou_lucro:
            print("✅ PARABÉNS! Você passou no desafio! O quebra-cabeça foi montado perfeitamente.")
        else:
            print("❌ ERRO! Os valores não batem com o esperado.")
            if not passou_limite:
                print(f"    - A soma de limites esperada era aprox. R$ 16,400.00")
            if not passou_lucro:
                print(f"    - O lucro esperado era aprox. R$ 3,154.83")
    except Exception as e:
        print(f"\n❌ ERRO FATAL na execução do seu código:")
        print(f"Detalhes do erro: {e}")

if __name__ == "__main__":
    test_desafio()
