'''
Implementação do algoritmo Simplex baseada na aula do professor Goya.
Uso autorizado com a ressalva de explicitar a origem do conteúdo.

Extensão: bounded variable simplex.
Quando bounds é fornecido, variáveis que atingem seu upper bound durante
o ratio test são "flipadas" (substituição x_j = u_j - y_j) sem adicionar
linhas à matriz A. Reduz memória de O(n²) para O(n).
'''
import numpy as np


def print_tableau(tableau):
    """Imprime o tableau final do Simplex no stdout.

    Utilitário de depuração para inspecionar visualmente o estado da
    matriz do Simplex (restrições, slacks e linha objetivo).

    Args:
        tableau (numpy.ndarray): Matriz do tableau (m+1) × (total+1) ao
            final da otimização.

    Returns:
        None: A função apenas escreve no stdout.
    """
    print("\nTableau final:")
    print(tableau)


def print_result(tableau, it, z):
    """Imprime um resumo do resultado do Simplex no stdout.

    Exibe o número de iterações executadas e o tableau final.

    Args:
        tableau (numpy.ndarray): Matriz do tableau final.
        it (int): Número de iterações realizadas pelo Simplex.
        z (float): Valor da função objetivo na solução ótima.

    Returns:
        None: A função apenas escreve no stdout.
    """
    print("\nResultado do Simplex")
    print(f"Iteracoes: {it}")
    print_tableau(tableau)


def simplex(c, A, b, *, bounds=None, tol=1e-9, max_iter=10_000):
    """
    Simplex tabular com suporte opcional a upper bounds por variavel.

    Parametros
    ----------
    c      : coeficientes da funcao objetivo (maximizacao).
    A      : matriz de restricoes (A @ x <= b).
    b      : vetor de constantes (deve ser >= 0).
    bounds : lista de (lower, upper) por variavel.
             lower assume 0. Se None, comportamento original sem bounds.

    Como funciona o bound flip
    --------------------------
    Quando uma variavel entrante atingiria seu upper bound u_j antes de
    qualquer variavel basica sair:
      1. Atualiza o RHS:   tableau[:, -1] -= u_j * tableau[:, j]
      2. Nega a coluna:    tableau[:, j]  *= -1
    Isso equivale a substituir x_j = u_j - y_j no problema, onde y_j >= 0
    parte de zero. A variavel permanece nao-basica (nao ha mudanca de base),
    mas agora representa o complemento em relacao ao upper bound.
    """
    if np.any(b < -tol):
        raise ValueError(
            "Instancia inviavel: existem restricoes com b < 0 "
            "(Fase I nao implementada)"
        )
    if np.any(~np.isfinite(A)) or np.any(~np.isfinite(b)) or np.any(~np.isfinite(c)):
        raise ValueError("Instancia invalida: A, b e c devem ser finitos")

    m, n = A.shape
    total = n + m  # variaveis originais + slacks

    # Upper bounds: slacks nao tem limite superior
    upper = np.full(total, np.inf)
    if bounds is not None:
        for j, (_, u) in enumerate(bounds):
            upper[j] = float(u)

    # at_upper[j]: True se a variavel j esta com orientacao flipada no tableau.
    # No problema original isso significa x_j = upper[j] (nao-basica no UB).
    at_upper = np.zeros(total, dtype=bool)

    # Montar tableau inicial (todas as variaveis no lower bound = 0)
    tableau = np.zeros((m + 1, total + 1))
    tableau[:m, :n]      = A
    tableau[:m, n:total] = np.eye(m)
    tableau[:m, -1]      = b.copy()
    tableau[-1, :n]      = -c

    # -----------------------------------------------------------------------
    # Inicializacao esperta: variaveis que nao prejudicam nenhuma restricao
    # e tem objetivo positivo sao imediatamente fixadas no upper bound.
    # Para o LP de credito: clientes com PD abaixo da referencia (a_j <= 0)
    # recebem o limite maximo sem custo para a restricao de PD da carteira.
    # -----------------------------------------------------------------------
    if bounds is not None:
        for j in range(n):
            if not np.isfinite(upper[j]) or upper[j] <= tol:
                continue
            if tableau[-1, j] >= -tol:          # c_j <= 0: nao vale maximizar
                continue
            if np.any(A[:, j] > tol):           # alguma restricao limita: pula
                continue
            # Seguro flipar para o upper bound
            tableau[:, -1] -= upper[j] * tableau[:, j]
            tableau[:,  j] *= -1
            at_upper[j] = True

    # -----------------------------------------------------------------------
    # Laco principal do simplex
    # -----------------------------------------------------------------------
    it = 0
    while True:
        it += 1
        if it > max_iter:
            raise RuntimeError(
                "Numero maximo de iteracoes atingido (possivel ciclagem)"
            )

        # Regra de Bland: menor indice com reduced cost negativo
        obj_row = tableau[-1, :-1]
        neg_cols = np.where(obj_row < -tol)[0]
        if len(neg_cols) == 0:
            break  # otimo encontrado
        entering = int(neg_cols[0])

        col = tableau[:-1, entering]

        # Ratio test: distancia minima ate:
        # (1) variavel basica atingir lower bound 0 -> RHS[i] / col[i]
        # (2) variavel entrante atingir upper bound -> upper[entering]
        ratios = np.where(col > tol, tableau[:-1, -1] / col, np.inf)
        bound_ratio = upper[entering]
        min_basic   = float(np.min(ratios))
        min_ratio   = min(min_basic, bound_ratio)

        if np.isinf(min_ratio):
            raise Exception("Problema ilimitado")

        # Bound flip: variavel entrante atinge seu upper bound antes das basicas
        if np.isfinite(bound_ratio) and bound_ratio <= min_basic + tol:
            tableau[:, -1] -= bound_ratio * tableau[:, entering]
            tableau[:, entering] *= -1
            at_upper[entering] = not at_upper[entering]
            continue

        # Pivotamento normal (Bland no desempate)
        candidate_rows = np.where(np.isclose(ratios, min_ratio, atol=tol))[0]
        pivot_row = int(candidate_rows[0])

        pivot = tableau[pivot_row, entering]
        tableau[pivot_row, :] /= pivot
        for i in range(m + 1):
            if i != pivot_row:
                tableau[i, :] -= tableau[i, entering] * tableau[pivot_row, :]

    # -----------------------------------------------------------------------
    # Extrair solucao considerando variaveis flipadas
    # at_upper[j] = True  -> tableau armazena y_j = upper[j] - x_j
    # at_upper[j] = False -> tableau armazena x_j diretamente
    # -----------------------------------------------------------------------
    x = np.zeros(n)
    for j in range(n):
        col = tableau[:-1, j]
        nz  = np.where(np.abs(col) > tol)[0]
        if len(nz) == 1 and np.abs(col[nz[0]] - 1.0) < 10 * tol:
            # Variavel basica: le o valor do tableau
            val  = max(0.0, tableau[nz[0], -1])
            x[j] = (upper[j] - val) if at_upper[j] else val
        elif at_upper[j]:
            x[j] = upper[j]           # nao-basica no upper bound
        # else: x[j] = 0              # nao-basica no lower bound

    z = tableau[-1, -1]
    return x, z, it