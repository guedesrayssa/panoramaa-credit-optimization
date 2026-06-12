from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List


@dataclass
class SolverResult:
    x:           List[float]
    z:           float
    n_iteracoes: int
    tempo_ms:    float
    status:      str


class BaseSolver(ABC):

    @property
    @abstractmethod
    def nome(self) -> str:
        ...

    @abstractmethod
    def solve(self, c, A, b, bounds, **kwargs) -> SolverResult:
        ...
