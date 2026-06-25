import time
from ortools.linear_solver import pywraplp

from .base import BaseSolver, SolverResult

# Tolerância numérica adicionada ao RHS de cada restrição.
# Evita degeneração quando b = 0.0 exato causa MPSOLVER_ABNORMAL no GLOP.
# Matematicamente negligível: permite desvio de 1e-6 no balanço de PD da carteira.
_RHS_EPSILON = 1e-6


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
            # Adiciona epsilon ao RHS para evitar degeneração numérica com b=0.0
            ct = solver.Constraint(-solver.infinity(), float(rhs) + _RHS_EPSILON)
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

        status_str = _STATUS.get(code, "ABNORMAL")

        # Só lê solution_value() se o solver encontrou uma solução válida
        if status_str in ("OPTIMAL", "FEASIBLE"):
            x = [L[j].solution_value() for j in range(n)]
            z = solver.Objective().Value()
        else:
            print(f"[OR-Tools] Solver retornou status: {status_str} — retornando solucao zero.")
            x = [0.0] * n
            z = 0.0

        return SolverResult(
            x=x,
            z=z,
            n_iteracoes=solver.iterations(),
            tempo_ms=round(elapsed, 2),
            status=status_str,
        )
