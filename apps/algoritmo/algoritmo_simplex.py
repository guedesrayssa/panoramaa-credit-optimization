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


def _simplex_uma_restricao(c, A, b, bounds, tol):
    """Simplex de variaveis limitadas para o caso de restricao unica (m = 1).

    E a forma REVISADA e vetorizada do mesmo metodo simplex usado abaixo, porem
    explorando que o LP de credito tem uma unica restricao de acoplamento. Com
    m = 1 nao e preciso reescrever um tableau O(n) a cada pivo: basta acompanhar
    a variavel basica, o multiplicador dual ``lambda`` e os custos reduzidos
    ``c_j - lambda * a_j``. Sob esse olhar, o caminho do simplex e:

    1. Bound flips iniciais (lambda = 0): variaveis que nao consomem a restricao
       (``a_j <= 0``) e tem lucro (``c_j > 0``) vao ao seu teto — exatamente a
       "inicializacao esperta"/flip-init do simplex tabular.
    2. A entrante de custo reduzido favoravel e sempre a de maior eficiencia
       ``c_j / a_j`` (regra de Dantzig). Processando nessa ordem, cada variavel
       que cabe no orcamento restante sofre um bound flip (vai ao teto) e ocorre
       no maximo UM pivo de troca de base: a variavel de corte entra fracionada
       e a folga deixa a base. A partir dai nenhuma variavel de menor eficiencia
       tem custo reduzido positivo, logo a solucao e otima.

    Os bound flips do passo 2 sao aplicados em lote (bound-flipping ratio test
    vetorizado), o que reduz a complexidade de O(n^2) para O(n log n) — dominada
    pela ordenacao por eficiencia — mantendo o mesmo vertice otimo e a
    viabilidade por construcao (nunca excede orcamento nem cap).

    Args:
        c: Coeficientes do objetivo (maximizacao).
        A: Matriz 1 x n (uma unica restricao de acoplamento).
        b: Lado direito (vetor de tamanho 1).
        bounds: Lista de (lower, upper) por variavel; lower assumido 0.
        tol: Tolerancia numerica.

    Returns:
        tuple: ``(x, z, it)`` — limites otimos, valor objetivo e contagem de
        passos (bound flips + eventual pivo).
    """
    c   = np.asarray(c, dtype=float)
    a   = np.asarray(A, dtype=float)[0]
    rhs = float(np.asarray(b, dtype=float)[0])
    n   = c.shape[0]
    cap = np.fromiter((float(u) for _, u in bounds), dtype=np.float64, count=n)

    escala = max(1.0, float(np.max(np.abs(a)))) if n else 1.0
    eps = tol * escala

    x  = np.zeros(n, dtype=float)
    it = 0

    # Passo 1: variaveis que so ajudam (a_j <= 0, c_j > 0) vao ao teto.
    livre = (a <= eps) & (c > 0.0)
    x[livre] = cap[livre]
    it += int(np.count_nonzero(livre))

    # Folga basica restante (>= rhs >= 0, pois a_j <= 0 nas variaveis livres).
    folga = rhs - float(np.dot(a[livre], cap[livre]))

    # Passo 2: variaveis que consomem a restricao (a_j > 0, c_j > 0), na ordem
    # de eficiencia decrescente, ate o orcamento (folga) esgotar.
    cons = np.where((a > eps) & (c > 0.0))[0]
    if cons.size and folga > eps:
        eff = c[cons] / a[cons]
        # 'stable' garante desempate por indice -> deterministico entre maquinas.
        ordem = cons[np.argsort(-eff, kind="stable")]
        a_o   = a[ordem]
        cap_o = cap[ordem]
        consumo = np.cumsum(a_o * cap_o)  # folga consumida ao encher cada um

        # Bound-flipping ratio test em lote: os que cabem inteiros vao ao teto.
        k = int(np.count_nonzero(consumo <= folga + eps))
        x[ordem[:k]] = cap_o[:k]
        it += k

        # Variavel de corte entra fracionada (unico pivo de troca de base).
        if k < ordem.size:
            consumido = float(consumo[k - 1]) if k > 0 else 0.0
            resto = folga - consumido
            if resto > eps:
                x[ordem[k]] = resto / a_o[k]  # garantidamente dentro do cap
                it += 1

    z = float(c @ x)
    return x, z, max(it, 1)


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

    # Caminho rapido: o LP de credito tem uma unica restricao de acoplamento
    # (m = 1). Nesse caso o simplex revisado vetorizado resolve em O(n log n)
    # o mesmo otimo (e sempre viavel), sem reescrever um tableau O(n) por pivo.
    # Para m > 1 (uso generico) mantem-se o simplex tabular completo abaixo.
    if bounds is not None and m == 1:
        return _simplex_uma_restricao(c, A, b, bounds, tol)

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

    # Base inicial: a folga (slack) de cada linha e a sua variavel basica.
    # basis[i] = indice da variavel basica na linha i. Manter esse mapa e
    # essencial para o ratio test conhecer o upper bound da propria variavel
    # basica (caso antes ignorado, que gerava solucoes inviaveis x > cap).
    basis = np.arange(n, total)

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
        rhs = tableau[:-1, -1]
        ub_basis = upper[basis]  # upper bound da basica de cada linha (inf p/ slacks)

        # Ratio test do simplex de variaveis LIMITADAS — os tres limites para o
        # passo da variavel entrante:
        #   (1) a basica DESCE ate seu lower bound 0   -> col > 0:           rhs / col
        #   (2) a basica SOBE ate seu upper bound      -> col < 0 e ub finito:
        #       (rhs - ub) / col   <-- caso antes IGNORADO; sem ele uma variavel
        #       basica crescia alem do seu cap, gerando solucao inviavel/subotima
        #   (3) a propria entrante atinge seu upper bound -> upper[entering]
        ratio_low = np.where(col > tol, rhs / col, np.inf)
        ratio_up  = np.where(
            (col < -tol) & np.isfinite(ub_basis),
            (rhs - ub_basis) / col,
            np.inf,
        )
        row_ratio = np.minimum(ratio_low, ratio_up)

        bound_ratio = upper[entering]
        min_row = float(np.min(row_ratio))
        t_star  = min(min_row, bound_ratio)

        if not np.isfinite(t_star):
            raise Exception("Problema ilimitado")

        # Caso (3): a entrante apenas troca de bound (bound flip), sem mudar a base.
        if np.isfinite(bound_ratio) and bound_ratio <= min_row + tol:
            tableau[:, -1] -= bound_ratio * tableau[:, entering]
            tableau[:, entering] *= -1
            at_upper[entering] = not at_upper[entering]
            continue

        # Linha que limita o passo; desempate por Bland (menor indice de basica).
        cand = np.where(row_ratio <= t_star + tol)[0]
        pivot_row = int(cand[np.argmin(basis[cand])])
        leaving = int(basis[pivot_row])

        # Caso (2): a basica sai PELO upper bound. Flipa a variavel que sai para
        # o seu teto (mesma substituicao x = u - y do bound flip) antes do pivo,
        # para que ela permaneca nao-basica no upper bound. col[pivot_row] < 0
        # garante que o limite que atuou foi o superior (ratio_up).
        if col[pivot_row] < -tol:
            u_l = upper[leaving]
            tableau[:, -1] -= u_l * tableau[:, leaving]
            tableau[:, leaving] *= -1
            at_upper[leaving] = not at_upper[leaving]

        # Pivotamento normal (vetorizado) e atualizacao da base.
        pivot = tableau[pivot_row, entering]
        tableau[pivot_row, :] /= pivot
        # Pivotamento vetorizado: elimina o loop Python substituindo todas as
        # linhas de uma vez com operações de broadcasting do NumPy
        factors = tableau[:, entering].copy()
        factors[pivot_row] = 0.0  # preserva a linha pivo
        tableau -= factors[:, np.newaxis] * tableau[pivot_row, :]
        basis[pivot_row] = entering

    # -----------------------------------------------------------------------
    # Extrair a solucao a partir da base explicita e da orientacao at_upper.
    # Para cada variavel j, o valor de trabalho t_j vale RHS da sua linha (se
    # basica) ou 0 (se nao-basica). A orientacao traduz t_j de volta em x_j:
    #   at_upper[j] = True  -> x_j = upper[j] - t_j  (tableau guarda y_j = u - x)
    #   at_upper[j] = False -> x_j = t_j
    # -----------------------------------------------------------------------
    x = np.where(at_upper[:n], upper[:n], 0.0).astype(float)  # supoe nao-basicas
    for i in range(m):
        j = int(basis[i])
        if j < n:  # ignora variaveis de folga (slacks)
            t_val = max(0.0, float(tableau[i, -1]))
            x[j] = upper[j] - t_val if at_upper[j] else t_val

    z = float(np.asarray(c, dtype=float) @ x)
    return x, z, it