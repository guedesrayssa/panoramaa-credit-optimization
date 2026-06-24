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
    print("\nTableau final:")
    print(tableau)


def print_result(tableau, it, z):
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
    # Usa fromiter para preencher o array de uma vez, sem loop Python
    upper = np.full(total, np.inf)
    if bounds is not None:
        upper[:n] = np.fromiter((float(u) for _, u in bounds), dtype=np.float64, count=n)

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
        # Condições vetorizadas para flipar variáveis imediatamente para o upper bound:
        # 1. Upper bound finito e maior que tolerância
        cond_finite = np.isfinite(upper[:n]) & (upper[:n] > tol)
        # 2. Custo reduzido negativo (tableau[-1, j] < -tol, ou seja, c_j > tol no tableau inicial)
        cond_cost = tableau[-1, :n] < -tol
        # 3. Não prejudica nenhuma restrição (A[:, j] <= tol para todas as linhas)
        cond_no_limit = ~np.any(A > tol, axis=0)

        flip_mask = cond_finite & cond_cost & cond_no_limit
        if np.any(flip_mask):
            cols_to_flip = np.where(flip_mask)[0]
            # Ajustar o RHS (última coluna do tableau)
            adjustment = np.sum(upper[cols_to_flip] * tableau[:, cols_to_flip], axis=1)
            tableau[:, -1] -= adjustment
            # Multiplicar as colunas flipadas por -1
            tableau[:, cols_to_flip] *= -1
            at_upper[cols_to_flip] = True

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
        # Usa máscara booleana + argmax para encontrar a variável entrante sem
        # alocar um array gigante de índices a cada iteração (O(n) -> O(1) de memória)
        obj_row = tableau[-1, :-1]
        mask = obj_row < -tol

        # Log periódico: conta pendentes apenas quando necessário para o print
        if it % 100 == 0 or it == 1:
            n_pending = int(np.count_nonzero(mask))
            print(f"[Simplex] Iteracao {it:05d} | Variaveis pendentes: {n_pending:6d} | Z atual: {tableau[-1, -1]:.2f}")

        if not mask.any():
            break  # otimo encontrado
        entering = int(np.argmax(mask))  # primeiro True = menor indice (Bland)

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
        # Pivotamento vetorizado: elimina o loop Python substituindo todas as
        # linhas de uma vez com operações de broadcasting do NumPy
        factors = tableau[:, entering].copy()
        factors[pivot_row] = 0.0  # preserva a linha pivo
        tableau -= factors[:, np.newaxis] * tableau[pivot_row, :]

    # -----------------------------------------------------------------------
    # Extrair solucao considerando variaveis flipadas
    # at_upper[j] = True  -> tableau armazena y_j = upper[j] - x_j
    # at_upper[j] = False -> tableau armazena x_j diretamente
    # -----------------------------------------------------------------------
    # Identificar colunas básicas de forma vetorizada
    col_abs = np.abs(tableau[:-1, :n])  # formato (m, n)
    nz_count = np.sum(col_abs > tol, axis=0)  # contagem de elementos não nulos por coluna
    row_indices = np.argmax(col_abs > tol, axis=0)  # índice da linha do pivô potencial
    
    val_at_pivot = tableau[row_indices, np.arange(n)]
    is_basic = (nz_count == 1) & (np.abs(val_at_pivot - 1.0) < 10 * tol)

    # Obter os valores básicos correspondentes (maximo com 0 para evitar negativos numéricos)
    rhs_vals = np.maximum(0.0, tableau[row_indices, -1])

    # Aplicar regras de bound flip e canônicas
    x_basic = np.where(at_upper[:n], upper[:n] - rhs_vals, rhs_vals)
    x_non_basic = np.where(at_upper[:n], upper[:n], 0.0)
    
    x = np.where(is_basic, x_basic, x_non_basic)

    z = tableau[-1, -1]
    return x, z, it