#pytest apps/test_simplex.py
# fonte: https://developers.google.com/optimization/introduction/python#lp

"""Testes do solver Simplex próprio comparado ao OR-Tools (GLOP).

Resolve o mesmo problema de PL (montado a partir dos dados mock) com a
implementação própria de Simplex e com o GLOP, conferindo que o valor ótimo e
o vetor solução coincidem dentro da tolerância numérica.
"""


import numpy as np
import pytest
from ortools.linear_solver import pywraplp

from algoritmo.algoritmo_simplex import simplex
from algoritmo.lp_builder import build_lp
from algoritmo.mock_data import load_mock_data
from algoritmo.preprocess import preprocess


def ortools(c, A, b, bounds=None):
    """Resolve o PL de maximização com o solver GLOP do OR-Tools (referência).

    Args:
        c (np.ndarray): Coeficientes da função objetivo.
        A (np.ndarray): Matriz de coeficientes das restrições (Ax <= b).
        b (np.ndarray): Vetor de limites das restrições.
        bounds (list[tuple] | None, optional): Limites (lower, upper) por
            variável. Se None, usa [0, +infinito). Defaults to None.

    Returns:
        tuple[np.ndarray, float]: Vetor solução e valor ótimo da objetivo.

    Raises:
        RuntimeError: Se o solver não puder ser criado ou não houver solução ótima.
    """
    solver = pywraplp.Solver.CreateSolver("GLOP")
    if not solver:
        raise RuntimeError("Nao foi possivel criar o solver GLOP")

    m, n = A.shape
    infinity = solver.infinity()

    x = [
        solver.NumVar(0.0, float(bounds[j][1]) if bounds else infinity, f"x_{j}")
        for j in range(n)
    ]

    for j in range(m):
        ct = solver.Constraint(-infinity, float(b[j]), f"c_{j}")
        for i in range(n):
            ct.SetCoefficient(x[i], float(A[j, i]))

    objective = solver.Objective()
    for i in range(n):
        objective.SetCoefficient(x[i], float(c[i]))
    objective.SetMaximization()

    result_status = solver.Solve()
    if result_status != pywraplp.Solver.OPTIMAL:
        raise RuntimeError(f"Sem solucao otima (status={result_status})")

    return np.array([v.solution_value() for v in x]), objective.Value()


def test_simplex_vs_ortools():
    """Verifica que o Simplex próprio e o OR-Tools (GLOP) chegam ao mesmo ótimo e solução."""
    r, u, lgd = 0.0175, 0.75, 0.80
    T = 12
    l_min, l_max, pd_fin_ref = 200, 25_000, 0.02
    pd_ref = 0.08

    df = load_mock_data()
    df_s = preprocess(df, r, u, lgd, T)
    lp = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)

    assert lp is not None

    print("\nSimplex:")
    x_s, z_s, n_iter = simplex(lp["c"], lp["A"], lp["b"], bounds=lp["bounds"])
    print(f"z = {z_s:.6f}, iteracoes = {n_iter}")
    print(f"x = {x_s}")

    print("\nOR-Tools (GLOP)")
    x_o, z_o = ortools(lp["c"], lp["A"], lp["b"], bounds=lp["bounds"])
    print(f"z = {z_o:.6f}")
    print(f"x = {x_o}")

    print("\nDiferenças")
    print(f"|z_s - z_o| = {abs(z_s - z_o):.2e}")
    print(f"max|x_s - x_o| = {np.max(np.abs(x_s - x_o)):.2e}")

    assert z_s == pytest.approx(z_o, rel=1e-6, abs=1e-6)
    np.testing.assert_allclose(x_s, x_o, rtol=1e-5, atol=1e-5)
