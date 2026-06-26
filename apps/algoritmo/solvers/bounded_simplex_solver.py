"""Módulo do solver simplex com variáveis limitadas (bounded simplex).

Este módulo é responsável por:
- Adaptar a implementação própria do algoritmo simplex (algoritmo_simplex)
  ao contrato BaseSolver
- Medir o tempo de resolução e normalizar a saída em um SolverResult
"""

import time
import numpy as np

from .. import algoritmo_simplex as _s
from .base import BaseSolver, SolverResult


class BoundedSimplexSolver(BaseSolver):
    """Solver de programação linear baseado no simplex com variáveis limitadas.

    Implementação concreta de BaseSolver que delega a resolução à
    implementação própria do algoritmo simplex (algoritmo_simplex), com
    suporte a limites (bounds) nas variáveis de decisão.

    Attributes:
        nome (str): Identificador do solver ('bounded_simplex').
    """

    nome = "bounded_simplex"

    def solve(self, c, A, b, bounds, **kwargs) -> SolverResult:
        """Resolve o problema de programação linear via simplex com bounds.

        Invoca o algoritmo simplex próprio para maximizar a função objetivo
        sujeita às restrições e aos limites das variáveis, medindo o tempo de
        execução e convertendo o vetor solução (possivelmente um ndarray) em
        lista para padronizar a saída.

        Args:
            c: Vetor de coeficientes da função objetivo.
            A: Matriz de coeficientes das restrições.
            b: Vetor de termos independentes (lado direito) das restrições.
            bounds: Limites inferior e superior de cada variável de decisão,
                no formato [(lower, upper), ...].
            **kwargs: Parâmetros adicionais. Aceita 'max_iter' (int, optional),
                número máximo de iterações do simplex. Defaults to 10000.

        Returns:
            SolverResult: Resultado da resolução, contendo o vetor solução, o
            valor da função objetivo, o número de iterações, o tempo gasto em
            milissegundos e o status 'OPTIMAL'.
        """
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
