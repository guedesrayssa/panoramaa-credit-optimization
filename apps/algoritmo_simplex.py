'''
Implementação do algoritmo Simplex baseada na aula do professor Goya.
Uso autorizado com a ressalva de explicitar a origem do conteúdo.
'''

import numpy as np

def print_tableau(tableau):
    print("\nTableau final:")
    print(tableau)


def print_result(tableau, it, z):
    print("\nResultado do Simplex")
    print(f"Iteracoes: {it}")
    print_tableau(tableau)
# c: Coeficientes da função objetivo
# A: Matriz de coeficientes das restrições
# b: Vetor de constantes das restrições
def simplex(c, A, b, *, tol=1e-9, max_iter=10_000):

    # Validacoes basicas para evitar instancias inviaveis sem Fase I
    if np.any(b < -tol):
        raise ValueError("Instancia inviavel: existem restricoes com b < 0 (Fase I nao implementada)")
    if np.any(~np.isfinite(A)) or np.any(~np.isfinite(b)) or np.any(~np.isfinite(c)):
        raise ValueError("Instancia invalida: A, b e c devem ser finitos")

    m, n = A.shape  # Define m (número de restrições) e n (número de variáveis), baseado no tamanho de A

    # Montar o tableau inicial
    tableau = np.zeros((m + 1, n + m + 1))  # Cria o tableau

    # Inserir A
    tableau[:m, :n] = A  # Inseri A no tableu

    # Inseri as variaveis de folga no tableu
    tableau[:m, n:n+m] = np.eye(m)  # eye(m): matriz identidade m x m

    # Inseri b no tableu
    tableau[:m, -1] = b  # Coloca b na última coluna

    # Função objetivo
    tableau[-1, :n] = -c # Coloca -c na última linha

    it = 0
    while True:
        it += 1
        if it > max_iter:
            raise RuntimeError("Numero maximo de iteracoes atingido (possivel ciclagem)")

        # Escolher variavel que entra: usa tolerancia e regra de Bland para evitar ciclagem
        last_row = tableau[-1, :-1]
        neg_cols = np.where(last_row < -tol)[0]
        if len(neg_cols) == 0:
            break  # ótimo encontrado

        pivot_col = int(neg_cols[0])  # Bland: menor indice negativo

        # Teste do quociente mínimo
        ratios = []
        for i in range(m):
            if tableau[i, pivot_col] > tol:
                ratios.append(tableau[i, -1] / tableau[i, pivot_col])
            else:
                ratios.append(np.inf)

        if np.all(np.isinf(ratios)):
            raise Exception("Problema ilimitado")

        # Bland no desempate do quociente minimo
        min_ratio = np.min(ratios)
        candidate_rows = np.where(np.isclose(ratios, min_ratio, atol=tol))[0]
        pivot_row = int(candidate_rows[0])

        # Pivotamento
        pivot = tableau[pivot_row, pivot_col]
        tableau[pivot_row, :] /= pivot

        for i in range(m + 1):
            if i != pivot_row:
                tableau[i, :] -= tableau[i, pivot_col] * tableau[pivot_row, :]

    # Extraindo solução: verifica se a coluna inteira é vetor unitário
    # (evita leitura incorreta de variáveis não-básicas em casos degenerados)
    x = np.zeros(n)
    for j in range(n):
        col = tableau[:-1, j]
        nonzeros = np.where(np.abs(col) > tol)[0]
        if len(nonzeros) == 1 and np.abs(col[nonzeros[0]] - 1.0) < 10 * tol:
            x[j] = max(0.0, tableau[nonzeros[0], -1])

    z = tableau[-1, -1]

    print_result(tableau, it, z)

    return x, z