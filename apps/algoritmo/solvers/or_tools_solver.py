"""Módulo do solver de programação linear baseado no OR-Tools (GLOP).

Este módulo é responsável por:
- Adaptar o solver GLOP do Google OR-Tools ao contrato BaseSolver
- Montar o modelo de programação linear (variáveis, restrições e objetivo)
  a partir das entradas padronizadas
- Medir o tempo de resolução e normalizar a saída em um SolverResult
"""

import time
from ortools.linear_solver import pywraplp

from .base import BaseSolver, SolverResult

# Tolerância numérica adicionada ao RHS de cada restrição.
# Evita degeneração quando b = 0.0 exato causa MPSOLVER_ABNORMAL no GLOP.
# Matematicamente negligível: permite desvio de 1e-6 no balanço de PD da carteira.
_RHS_EPSILON = 1e-6


class ORToolsSolver(BaseSolver):
    """Solver de programação linear baseado no OR-Tools (backend GLOP).

    Implementação concreta de BaseSolver que utiliza o solver GLOP do Google
    OR-Tools para resolver problemas de maximização linear contínuos.

    Attributes:
        nome (str): Identificador do solver ('or_tools').
    """

    nome = "or_tools"

    def solve(self, c, A, b, bounds, **kwargs) -> SolverResult:
        """Resolve o problema de programação linear usando o GLOP do OR-Tools.

        Monta o modelo criando uma variável contínua por coluna (respeitando
        seus limites), adicionando uma restrição do tipo A·x <= b por linha e
        configurando a função objetivo para maximização. Em seguida resolve o
        modelo, mede o tempo de execução e mapeia o código de status do
        OR-Tools para um rótulo textual padronizado.

        Args:
            c: Vetor de coeficientes da função objetivo.
            A: Matriz de coeficientes das restrições.
            b: Vetor de termos independentes (lado direito) das restrições.
            bounds: Limites inferior e superior de cada variável de decisão,
                no formato [(lower, upper), ...].
            **kwargs: Parâmetros adicionais (não utilizados por este solver).

        Returns:
            SolverResult: Resultado da resolução, contendo o vetor solução, o
            valor da função objetivo, o número de iterações, o tempo gasto em
            milissegundos e o status mapeado ('OPTIMAL', 'FEASIBLE',
            'INFEASIBLE', 'UNBOUNDED' ou 'UNKNOWN').
        """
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
