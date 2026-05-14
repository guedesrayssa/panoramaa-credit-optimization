'''
Este código implementa o algoritmo Simplex, essa implementação foi baseada na aula do professor Goya, ao ser comentado
com ele sobre a utilização desse mesmo código ele somente pediu para deixar explícito que esse código foi extraido
da aula dele.
'''

import numpy as np

def print_tableau(tableau):
    print("\nTableau atual:")
    print(tableau)
# c: Coeficientes da função objetivo
# A: Matriz de coeficientes das restrições
# b: Vetor de constantes das restrições
def simplex(c, A, b):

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

    print_tableau(tableau)

    while True:
        # Escolher variável que entra (coeficiente mais negativo na última linha)
        pivot_col = np.argmin(tableau[-1, :-1])

        if tableau[-1, pivot_col] >= 0:
            break  # ótimo encontrado

        # Teste do quociente mínimo
        ratios = []
        for i in range(m):
            if tableau[i, pivot_col] > 0:
                ratios.append(tableau[i, -1] / tableau[i, pivot_col])
            else:
                ratios.append(np.inf)

        pivot_row = np.argmin(ratios)

        if ratios[pivot_row] == np.inf:
            raise Exception("Problema ilimitado")

        # Pivotamento
        pivot = tableau[pivot_row, pivot_col]
        tableau[pivot_row, :] /= pivot

        for i in range(m + 1):
            if i != pivot_row:
                tableau[i, :] -= tableau[i, pivot_col] * tableau[pivot_row, :]

        print_tableau(tableau)

    # Extraindo solução: verifica se a coluna inteira é vetor unitário
    # (evita leitura incorreta de variáveis não-básicas em casos degenerados)
    x = np.zeros(n)
    for j in range(n):
        col = tableau[:-1, j]
        nonzeros = np.where(np.abs(col) > 1e-8)[0]
        if len(nonzeros) == 1 and np.abs(col[nonzeros[0]] - 1.0) < 1e-8:
            x[j] = max(0.0, tableau[nonzeros[0], -1])

    z = tableau[-1, -1]

    return x, z