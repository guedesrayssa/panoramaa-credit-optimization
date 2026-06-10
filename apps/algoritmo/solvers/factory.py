from .bounded_simplex_solver import BoundedSimplexSolver
from .or_tools_solver import ORToolsSolver
from .base import BaseSolver

_REGISTRY: dict[str, type[BaseSolver]] = {
    "bounded_simplex": BoundedSimplexSolver,
    "or_tools":        ORToolsSolver,
}


def get_solver(nome: str) -> BaseSolver:
    cls = _REGISTRY.get(nome)
    if cls is None:
        raise ValueError(
            f"Solver '{nome}' desconhecido. "
            f"Disponiveis: {list(_REGISTRY)}"
        )
    return cls()


def solvers_disponiveis() -> list[str]:
    return list(_REGISTRY.keys())
