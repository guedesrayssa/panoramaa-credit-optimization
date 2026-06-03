import time
from ortools.linear_solver import pywraplp

from .base import BaseSolver, SolverResult


class ORToolsSolver(BaseSolver):
    nome = "or_tools"

    def solve(self, c, A, b, bounds, **kwargs) -> SolverResult:
        solver = pywraplp.Solver.CreateSolver("GLOP")
        n = len(c)

        L = [
            solver.NumVar(float(bounds[j][0]), float(bounds[j][1]), f"L_{j}")
            for j in range(n)
        ]

        for row, rhs in zip(A, b):
            ct = solver.Constraint(-solver.infinity(), float(rhs))
            for j in range(n):
                ct.SetCoefficient(L[j], float(row[j]))

        obj = solver.Objective()
        for j in range(n):
            obj.SetCoefficient(L[j], float(c[j]))
        obj.SetMaximization()

        t0   = time.perf_counter()
        code = solver.Solve()
        elapsed = (time.perf_counter() - t0) * 1000

        _STATUS = {
            pywraplp.Solver.OPTIMAL:    "OPTIMAL",
            pywraplp.Solver.FEASIBLE:   "FEASIBLE",
            pywraplp.Solver.INFEASIBLE: "INFEASIBLE",
            pywraplp.Solver.UNBOUNDED:  "UNBOUNDED",
        }

        return SolverResult(
            x=[L[j].solution_value() for j in range(n)],
            z=solver.Objective().Value(),
            n_iteracoes=solver.iterations(),
            tempo_ms=round(elapsed, 2),
            status=_STATUS.get(code, "UNKNOWN"),
        )
