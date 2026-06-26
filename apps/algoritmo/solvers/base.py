"""Módulo de contrato base dos solvers de programação linear.

Este módulo é responsável por:
- Definir a estrutura padronizada de retorno dos solvers (SolverResult)
- Definir a interface base que todo solver concreto deve implementar
  (BaseSolver)

Exemplo de uso:
    >>> from apps.algoritmo.solvers.base import BaseSolver, SolverResult
    >>> class MeuSolver(BaseSolver):
    ...     nome = "meu_solver"
    ...     def solve(self, c, A, b, bounds, **kwargs):
    ...         ...
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List


@dataclass
class SolverResult:
    """Resultado padronizado da resolução de um problema de programação linear.

    Estrutura de dados imutável (dataclass) usada como contrato de saída comum
    a todos os solvers, garantindo que diferentes implementações retornem o
    resultado no mesmo formato.

    Attributes:
        x (List[float]): Vetor solução com o valor ótimo de cada variável de
            decisão.
        z (float): Valor da função objetivo na solução encontrada.
        n_iteracoes (int): Número de iterações realizadas pelo solver.
        tempo_ms (float): Tempo de resolução em milissegundos.
        status (str): Status final da resolução (ex.: 'OPTIMAL', 'FEASIBLE',
            'INFEASIBLE', 'UNBOUNDED', 'UNKNOWN').
    """

    x:           List[float]
    z:           float
    n_iteracoes: int
    tempo_ms:    float
    status:      str


class BaseSolver(ABC):
    """Interface base (contrato) para solvers de programação linear.

    Classe abstrata que define a interface comum que todo solver concreto deve
    implementar. Permite que solvers distintos (ex.: simplex próprio ou
    OR-Tools) sejam usados de forma intercambiável pela factory e pelos
    consumidores, sempre retornando um SolverResult.

    As subclasses devem expor um nome identificador e implementar o método
    solve com a lógica de resolução específica.
    """

    @property
    @abstractmethod
    def nome(self) -> str:
        """Nome identificador do solver.

        Usado para registro e seleção do solver na factory.

        Returns:
            str: Identificador único do solver (ex.: 'bounded_simplex').
        """
        ...

    @abstractmethod
    def solve(self, c, A, b, bounds, **kwargs) -> SolverResult:
        """Resolve um problema de programação linear.

        Método abstrato que cada solver concreto implementa com seu algoritmo
        específico. Resolve o problema de maximização sujeito a restrições de
        desigualdade (A·x <= b) e limites das variáveis.

        Args:
            c: Vetor de coeficientes da função objetivo.
            A: Matriz de coeficientes das restrições.
            b: Vetor de termos independentes (lado direito) das restrições.
            bounds: Limites inferior e superior de cada variável de decisão,
                no formato [(lower, upper), ...].
            **kwargs: Parâmetros adicionais específicos de cada solver
                (ex.: max_iter).

        Returns:
            SolverResult: Resultado da resolução, contendo o vetor solução,
            o valor da função objetivo, o número de iterações, o tempo gasto
            e o status final.
        """
        ...
