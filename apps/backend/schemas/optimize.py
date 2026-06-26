"""Módulo de schemas Pydantic para o fluxo de otimização.

Este módulo é responsável por:
- Definir o payload de solicitação de uma otimização (request)
- Representar os parâmetros padrão, o resultado por cliente e o resumo
- Estruturar as respostas de enfileiramento, status, revogação e controle
  da fila de tarefas

Os modelos aqui definidos cobrem os fluxos de request/response do recurso de
otimização, incluindo o disparo síncrono/assíncrono e o gerenciamento das
tarefas no Celery.
"""

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class OptimizeRequest(BaseModel):
    """Payload de solicitação de uma otimização.

    Modelo de request com os parâmetros de negócio que definem o problema de
    otimização a ser resolvido.

    Attributes:
        usuario_id (int): Identificador do usuário solicitante. Padrão é 1.
        dataset (Literal["mock", "file"]): Origem dos dados de entrada.
            Padrão é 'mock'.
        file_id (str | None): Identificador do arquivo de entrada, obrigatório
            quando dataset='file'.
        limit (int | None): Limite opcional de clientes a processar.
        pd_ref (float): Teto de inadimplência física (PD média), entre 0 e 1.
        pd_fin_ref (float): Teto de inadimplência financeira ponderada por PD,
            entre 0 e 1.
        lgd (float): Loss given default, entre 0 e 1.
        min_clientes (int | None): Mínimo de clientes (aceito por
            compatibilidade com a UI; sem restrição correspondente no LP).
        min_volume (float | None): Volume mínimo (aceito por compatibilidade
            com a UI; sem restrição correspondente no LP).
    """

    usuario_id: int = 1
    dataset: Literal["mock", "file"] = "mock"
    file_id: str | None = None
    limit: int | None = None
    pd_ref: float = Field(..., gt=0, le=1, description="Teto de inadimplência física (PD média).")
    pd_fin_ref: float = Field(..., gt=0, le=1, description="Teto de inadimplência financeira ponderada por PD.")
    lgd: float = Field(..., gt=0, le=1, description="Loss given default (0-1).")
    # Aceitos por compatibilidade com a UI; ainda não há restrição correspondente no LP.
    min_clientes: int | None = None
    min_volume: float | None = None

    @model_validator(mode="after")
    def _validate_file_id(self):
        """Valida a presença de file_id quando o dataset é um arquivo.

        Garante que, ao selecionar dataset='file', um identificador de
        arquivo seja informado.

        Returns:
            OptimizeRequest: A própria instância validada.

        Raises:
            ValueError: Se dataset='file' e file_id não for informado.
        """
        if self.dataset == "file" and not self.file_id:
            raise ValueError("file_id e obrigatorio quando dataset='file'.")
        return self


class OptimizeDefaults(BaseModel):
    """Parâmetros padrão sugeridos para uma otimização.

    Modelo de response que expõe os valores padrão dos parâmetros do modelo
    de otimização, usados como base na interface.

    Attributes:
        r (float): Taxa de juros aplicada.
        u (float): Limite superior unitário.
        lgd (float): Loss given default padrão.
        T (int): Horizonte de tempo (períodos).
        l_min (float): Limite mínimo concedido.
        l_max (float): Limite máximo concedido.
        pd_ref (float): Teto de PD física (PD média) padrão.
        pd_fin_ref (float): Teto de PD financeira ponderada padrão.
    """

    r: float
    u: float
    lgd: float
    T: int
    l_min: float
    l_max: float
    pd_ref: float
    pd_fin_ref: float


class ClientResult(BaseModel):
    """Resultado da otimização para um cliente individual.

    Modelo de response que descreve os valores calculados e a decisão de
    crédito de um cliente.

    Attributes:
        token (str): Identificador anônimo do cliente.
        PD (float): Probabilidade de inadimplência (probability of default).
        p (float): Probabilidade associada ao cliente.
        C (float): Custo associado ao cliente.
        pi_unit (float): Lucro unitário (pi) do cliente.
        L_star (float): Limite ótimo calculado.
        status (Literal["ACEITO", "RECUSADO"]): Decisão de crédito do cliente.
        motivo (str): Motivo da decisão tomada.
    """

    token: str
    PD: float
    p: float
    C: float
    pi_unit: float
    L_star: float
    status: Literal["ACEITO", "RECUSADO"]
    motivo: str


class OptimizeSummary(BaseModel):
    """Resumo consolidado de uma otimização.

    Modelo de response com os indicadores agregados do resultado da
    otimização.

    Attributes:
        status (Literal["APROVADA", "REPROVADA"]): Resultado geral da
            otimização.
        total_clientes (int): Total de clientes processados.
        aprovados (int): Quantidade de clientes aprovados.
        recusados (int): Quantidade de clientes recusados.
        pd_media (float): PD média da carteira resultante.
        valor_objetivo (float): Valor da função objetivo obtido.
    """

    status: Literal["APROVADA", "REPROVADA"]
    total_clientes: int
    aprovados: int
    recusados: int
    pd_media: float
    valor_objetivo: float


class OptimizeResponse(BaseModel):
    """Resposta completa de uma otimização.

    Modelo de response que agrega o resumo e os resultados individuais por
    cliente.

    Attributes:
        summary (OptimizeSummary): Resumo consolidado da otimização.
        clients (list[ClientResult]): Resultados por cliente.
    """

    summary: OptimizeSummary
    clients: list[ClientResult]


class OptimizeEnqueueResponse(BaseModel):
    """Resposta de enfileiramento de uma otimização assíncrona.

    Modelo de response retornado ao disparar uma otimização para
    processamento em background.

    Attributes:
        task_id (str): Identificador da tarefa de processamento (Celery).
    """

    task_id: str


class TaskStatusResponse(BaseModel):
    """Resposta de status de uma tarefa de otimização.

    Modelo de response usado para acompanhar o andamento de uma tarefa
    assíncrona.

    Attributes:
        task_id (str): Identificador da tarefa (Celery).
        status (str): Estado atual da tarefa.
        result (dict | None): Resultado da tarefa, quando concluída.
        error (str | None): Mensagem de erro, quando a tarefa falhou.
    """

    task_id: str
    status: str
    result: dict | None = None
    error: str | None = None


class TaskRevokeResponse(BaseModel):
    """Resposta de revogação de uma tarefa de otimização.

    Modelo de response retornado ao solicitar o cancelamento de uma tarefa.

    Attributes:
        task_id (str): Identificador da tarefa (Celery).
        revoked (bool): Indica se a tarefa foi efetivamente revogada.
    """

    task_id: str
    revoked: bool


class QueueControlResponse(BaseModel):
    """Resposta de controle de uma fila de tarefas.

    Modelo de response retornado ao pausar ou retomar o consumo de uma fila.

    Attributes:
        queue (str): Nome da fila controlada.
        action (Literal["pause", "resume"]): Ação aplicada à fila.
        detail (dict | list | None): Detalhes adicionais da operação.
    """

    queue: str
    action: Literal["pause", "resume"]
    detail: dict | list | None = None
