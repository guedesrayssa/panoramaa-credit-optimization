"""Testes dos solvers de PL (Bounded Simplex e OR-Tools).

Verificam:
- Que ambos os solvers concordam no valor ótimo e na solução por variável.
- Que o BoundedSimplexSolver reporta metadados de execução (iterações e tempo).
"""

import numpy as np
from algoritmo.solvers.bounded_simplex_solver import BoundedSimplexSolver
from algoritmo.solvers.or_tools_solver import ORToolsSolver


def test_solvers_concordam():
    """Verifica que Bounded Simplex e OR-Tools retornam status OPTIMAL com mesmo objetivo e solução."""
    c      = np.array([1.0, 0.6, 0.4])
    A      = np.array([[-0.01, 0.02, 0.04]])
    b      = np.array([0.0])
    bounds = [(0.0, 100.0), (0.0, 80.0), (0.0, 60.0)]

    r_bvs = BoundedSimplexSolver().solve(c, A, b, bounds)
    r_ort = ORToolsSolver().solve(c, A, b, bounds)

    assert r_bvs.status == "OPTIMAL", f"BVS falhou: {r_bvs.status}"
    assert r_ort.status == "OPTIMAL", f"OR-Tools falhou: {r_ort.status}"
    assert abs(r_bvs.z - r_ort.z) < 1e-4, \
        f"Objetivos divergem: BVS={r_bvs.z:.6f} vs OR-Tools={r_ort.z:.6f}"
    assert np.allclose(r_bvs.x, r_ort.x, atol=1e-3), \
        "Solucoes por variavel divergem"


def test_solver_retorna_iteracoes():
    """Verifica que o Bounded Simplex retorna status OPTIMAL e metadados (iterações e tempo) válidos."""
    c      = np.array([1.0, 0.5])
    A      = np.array([[-0.01, 0.02]])
    b      = np.array([0.0])
    bounds = [(0.0, 50.0), (0.0, 30.0)]

    r = BoundedSimplexSolver().solve(c, A, b, bounds)
    assert r.n_iteracoes >= 0
    assert r.tempo_ms > 0
    assert r.status == "OPTIMAL"
