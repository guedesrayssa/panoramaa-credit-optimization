"""Módulo factory de seleção de solvers de programação linear.

Este módulo é responsável por:
- Manter o registro de solvers concretos disponíveis, indexados por nome
- Instanciar o solver solicitado a partir de seu identificador
- Listar os solvers disponíveis para consumo externo
"""

from .bounded_simplex_solver import BoundedSimplexSolver
from .or_tools_solver import ORToolsSolver
from .base import BaseSolver

# Registro de solvers disponíveis, mapeando o nome do solver para sua classe.
_REGISTRY: dict[str, type[BaseSolver]] = {
    "bounded_simplex": BoundedSimplexSolver,
    "or_tools":        ORToolsSolver,
}


def get_solver(nome: str) -> BaseSolver:
    """Cria uma instância do solver correspondente ao nome informado.

    Factory que consulta o registro de solvers e instancia o solver
    associado ao identificador fornecido.

    Args:
        nome (str): Identificador do solver desejado (ex.: 'bounded_simplex',
            'or_tools').

    Returns:
        BaseSolver: Instância do solver solicitado.

    Raises:
        ValueError: Se o nome informado não corresponder a nenhum solver
            registrado.

    Example:
        >>> solver = get_solver("bounded_simplex")
        >>> resultado = solver.solve(c, A, b, bounds)
    """
    cls = _REGISTRY.get(nome)
    if cls is None:
        raise ValueError(
            f"Solver '{nome}' desconhecido. "
            f"Disponiveis: {list(_REGISTRY)}"
        )
    return cls()


def solvers_disponiveis() -> list[str]:
    """Lista os nomes dos solvers disponíveis no registro.

    Returns:
        list[str]: Lista com os identificadores de todos os solvers
        registrados.

    Example:
        >>> solvers_disponiveis()
        ['bounded_simplex', 'or_tools']
    """
    return list(_REGISTRY.keys())
