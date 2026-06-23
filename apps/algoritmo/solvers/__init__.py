"""Subpacote de solvers de programação linear.

Este subpacote é responsável por:
- Definir o contrato comum dos solvers (interface BaseSolver e estrutura
  de resultado SolverResult)
- Disponibilizar implementações concretas de solvers para problemas de
  programação linear (simplex com variáveis limitadas e OR-Tools/GLOP)
- Expor uma factory para selecionar o solver desejado pelo nome

Exemplo de uso:
    >>> from apps.algoritmo.solvers.factory import get_solver
    >>> solver = get_solver("bounded_simplex")
    >>> resultado = solver.solve(c, A, b, bounds)
"""
