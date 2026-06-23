"""Módulo de schemas Pydantic para comparação de solvers.

Este módulo é responsável por:
- Definir o payload de criação de uma comparação entre solvers
- Representar as informações de cada solver participante da comparação
- Estruturar a resposta consolidada com os deltas entre os solvers

Os modelos aqui definidos são usados nos fluxos de request/response do
recurso de comparações, que executa o mesmo problema em mais de um solver
(bounded simplex e OR-Tools) e confronta seus resultados.
"""

from typing import Optional

from pydantic import BaseModel


class ComparacaoCreate(BaseModel):
    """Payload de criação de uma comparação entre solvers.

    Modelo de request que define os dados necessários para iniciar uma
    comparação de solvers sobre uma mesma base de dados.

    Attributes:
        usuario_id (int): Identificador do usuário solicitante.
        parametros (dict): Parâmetros de otimização aplicados à comparação.
            Padrão é dicionário vazio.
        base_origem (Optional[str]): Origem da base de dados utilizada.
        base_hash (Optional[str]): Hash de identificação da base de dados.
        file_id (Optional[str]): Identificador do arquivo de entrada, quando
            a comparação parte de um upload.
        primary_execucao_id (Optional[int]): Identificador da execução
            primária usada como referência da comparação.
    """

    usuario_id:           int
    parametros:           dict = {}
    base_origem:          Optional[str] = None
    base_hash:            Optional[str] = None
    file_id:              Optional[str] = None
    primary_execucao_id:  Optional[int] = None


class SolverInfo(BaseModel):
    """Informações de execução de um solver na comparação.

    Modelo de response que descreve o resultado individual de um solver
    participante da comparação.

    Attributes:
        execucao_id (int): Identificador da execução associada ao solver.
        task_id (str): Identificador da tarefa de processamento (Celery).
        status (str): Status atual da execução do solver.
        solver (str): Nome do solver utilizado.
        valor_objetivo (Optional[float]): Valor da função objetivo obtido.
        tempo_execucao_ms (Optional[int]): Tempo de execução em milissegundos.
        num_iteracoes (Optional[int]): Número de iterações realizadas.
    """

    execucao_id:       int
    task_id:           str
    status:            str
    solver:            str
    valor_objetivo:    Optional[float] = None
    tempo_execucao_ms: Optional[int]   = None
    num_iteracoes:     Optional[int]   = None


class ComparacaoResponse(BaseModel):
    """Resposta consolidada de uma comparação entre solvers.

    Modelo de response que reúne os resultados de cada solver e os deltas
    calculados entre eles.

    Attributes:
        comparacao_id (int): Identificador da comparação.
        status (str): Status geral da comparação.
        bounded_simplex (Optional[SolverInfo]): Resultado do solver bounded
            simplex.
        or_tools (Optional[SolverInfo]): Resultado do solver OR-Tools.
        delta_objetivo (Optional[float]): Diferença entre os valores objetivo
            dos solvers.
        delta_tempo_ms (Optional[int]): Diferença de tempo de execução em
            milissegundos entre os solvers.
    """

    comparacao_id:   int
    status:          str
    bounded_simplex: Optional[SolverInfo] = None
    or_tools:        Optional[SolverInfo] = None
    delta_objetivo:  Optional[float]      = None
    delta_tempo_ms:  Optional[int]        = None
