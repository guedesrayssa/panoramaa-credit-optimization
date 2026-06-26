"""Montagem do problema de programação linear (LP) de crédito.

Este módulo é responsável por:
- Converter a base pré-processada no formato de entrada do solver Simplex.
- Definir a função objetivo (lucro esperado por cliente) a ser maximizada.
- Construir a restrição de acoplamento de PD financeira da carteira.
- Definir os bounds (capacidade máxima de limite) por cliente.
"""

import numpy as np

def build_lp(df, r, u, lgd, l_min, l_max, pd_fin_ref):
    """Monta o LP de maximização de lucro a partir da base pré-processada.

    A função objetivo maximiza o lucro esperado, com coeficiente por cliente
    ``c_j = p_j * pi_unit_j`` (probabilidade de contratação vezes retorno
    unitário). A única restrição de acoplamento controla a PD financeira
    média da carteira: ``sum((PD_j - pd_fin_ref) * L_j) <= 0``, ou seja, o
    excesso de PD dos clientes acima da referência deve ser compensado pelos
    clientes abaixo dela. Cada cliente tem upper bound igual à sua capacidade
    ``alpha_j * C_j``, limitada ao teto global ``l_max`` (e a 0 por baixo).

    Args:
        df (pandas.DataFrame): Base pré-processada com colunas ``p``,
            ``pi_unit``, ``alpha``, ``C`` e ``PD``.
        r (float): Taxa de juros mensal (não usada diretamente aqui; mantida
            por consistência da assinatura do pipeline).
        u (float): Taxa de utilização (idem).
        lgd (float): Loss given default (idem).
        l_min (float): Limite mínimo aceitável (idem; aplicado no pós-processo).
        l_max (float): Teto global de limite usado para limitar a capacidade.
        pd_fin_ref (float): PD financeira de referência da restrição da carteira.

    Returns:
        dict | None: Dicionário com ``c`` (objetivo), ``A`` e ``b``
        (restrição 1 × n), ``bounds`` (lista de (0, cap) por cliente) e
        ``cap`` (capacidades). Retorna None se a base estiver vazia.
    """
    n = len(df)
    if n == 0:
        return None

    # float64 para manter compatibilidade numerica com OR-Tools e o Simplex proprio
    c   = (df["p"] * df["pi_unit"]).to_numpy(dtype=float)
    cap = np.clip(
        df["alpha"].to_numpy(dtype=float) * df["C"].to_numpy(dtype=float),
        0.0,
        float(l_max),
    )
    # Garante upper bounds nao-negativos: clientes com C < 0 ficam com limite 0
    # (evita bounds invalidos (0, negativo) que causam ABNORMAL no OR-Tools)
    cap = np.maximum(cap, 0.0)

    # Unica restricao de acoplamento — 1 × n (antes era (n+1) × n)
    A = (df["PD"].to_numpy(dtype=float) - float(pd_fin_ref)).reshape(1, n)
    b = np.array([0.0])

    # Bounds por cliente com o cap correto (antes usava l_max global)
    bounds = [(0.0, float(ci)) for ci in cap]

    return {"c": c, "A": A, "b": b, "bounds": bounds, "cap": cap}