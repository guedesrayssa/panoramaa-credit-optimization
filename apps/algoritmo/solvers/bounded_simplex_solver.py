import time
import numpy as np

from .. import algoritmo_simplex as _s
from .base import BaseSolver, SolverResult


class BoundedSimplexSolver(BaseSolver):
    nome = "bounded_simplex"

    def solve(self, c, A, b, bounds, **kwargs) -> SolverResult:
        max_iter = kwargs.get("max_iter", 10_000)

        t0 = time.perf_counter()
        x, z, n_iter = _s.simplex(c, A, b, bounds=bounds, max_iter=max_iter)
        elapsed = (time.perf_counter() - t0) * 1000

        return SolverResult(
            x=x.tolist() if isinstance(x, np.ndarray) else list(x),
            z=float(z),
            n_iteracoes=int(n_iter),
            tempo_ms=round(elapsed, 2),
            status="OPTIMAL",
        )
