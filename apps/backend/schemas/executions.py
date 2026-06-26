"""Módulo de schemas Pydantic para execuções de otimização.

Este módulo é responsável por:
- Definir os payloads de criação, conclusão e falha de execuções (request)
- Representar o estado e os resultados de uma execução (response)
- Estruturar a resposta de enfileiramento de uma nova execução

Os modelos aqui definidos cobrem os fluxos de request/response do recurso de
execuções, desde a criação até o acompanhamento de status e resultados.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


# Estados possíveis do ciclo de vida de uma execução de otimização.
ExecutionStatus = Literal["em_fila", "em_execucao", "concluida", "falhou", "revogada"]


class ExecutionCreate(BaseModel):
    """Payload de criação de uma execução de otimização.

    Modelo de request com os dados necessários para registrar uma nova
    execução.

    Attributes:
        usuario_id (int): Identificador do usuário solicitante.
        parametros (dict[str, Any]): Parâmetros de otimização. Padrão é
            dicionário vazio.
        base_origem (str | None): Origem da base de dados (até 255 caracteres).
        base_hash (str | None): Hash de identificação da base (até 64
            caracteres).
    """

    usuario_id: int
    parametros: dict[str, Any] = Field(default_factory=dict)
    base_origem: str | None = Field(default=None, max_length=255)
    base_hash: str | None = Field(default=None, max_length=64)


class ExecutionComplete(BaseModel):
    """Payload de conclusão de uma execução.

    Modelo de request usado para marcar uma execução como concluída.

    Attributes:
        usuario_id (int): Identificador do usuário que conclui a execução.
    """

    usuario_id: int


class ExecutionFail(BaseModel):
    """Payload de falha de uma execução.

    Modelo de request usado para registrar a falha de uma execução,
    informando o motivo do erro.

    Attributes:
        usuario_id (int): Identificador do usuário associado à execução.
        mensagem_erro (str): Mensagem descritiva do erro (mínimo 1 caractere).
    """

    usuario_id: int
    mensagem_erro: str = Field(min_length=1)


class ExecutionResponse(BaseModel):
    """Representação completa de uma execução de otimização.

    Modelo de response com o estado e os resultados consolidados de uma
    execução.

    Attributes:
        execucao_id (int): Identificador da execução.
        usuario_id (int): Identificador do usuário dono da execução.
        file_id (str | None): Identificador do arquivo de entrada, se houver.
        timestamp_inicio (datetime | None): Momento de início da execução.
        timestamp_fim (datetime | None): Momento de término da execução.
        status (ExecutionStatus): Estado atual da execução.
        parametros (dict[str, Any]): Parâmetros usados na execução.
        base_origem (str | None): Origem da base de dados utilizada.
        base_hash (str | None): Hash de identificação da base de dados.
        num_clientes_entrada (int | None): Número de clientes de entrada.
        num_clientes_elegiveis (int | None): Número de clientes elegíveis.
        num_clientes_aprovados (int | None): Número de clientes aprovados.
        tempo_execucao_seg (Decimal | None): Tempo de execução em segundos.
        valor_objetivo_lp (Decimal | None): Valor da função objetivo do LP.
        lucro_total_realizado (Decimal | None): Lucro total realizado.
        mensagem_erro (str | None): Mensagem de erro, quando a execução falhou.
    """

    model_config = ConfigDict(from_attributes=True)

    execucao_id: int
    usuario_id: int
    file_id: str | None = None
    timestamp_inicio: datetime | None = None
    timestamp_fim: datetime | None = None
    status: ExecutionStatus
    parametros: dict[str, Any]
    base_origem: str | None = None
    base_hash: str | None = None
    num_clientes_entrada: int | None = None
    num_clientes_elegiveis: int | None = None
    num_clientes_aprovados: int | None = None
    tempo_execucao_seg: Decimal | None = None
    valor_objetivo_lp: Decimal | None = None
    lucro_total_realizado: Decimal | None = None
    mensagem_erro: str | None = None


class ExecutionStatusResponse(BaseModel):
    """Resposta resumida com o status de uma execução.

    Modelo de response usado para consultas leves de acompanhamento de
    status.

    Attributes:
        execucao_id (int): Identificador da execução.
        usuario_id (int): Identificador do usuário dono da execução.
        status (ExecutionStatus): Estado atual da execução.
        mensagem_erro (str | None): Mensagem de erro, quando a execução falhou.
    """

    execucao_id: int
    usuario_id: int
    status: ExecutionStatus
    mensagem_erro: str | None = None


class ExecucaoEnfileiradaResponse(BaseModel):
    """Resposta de enfileiramento de uma execução.

    Modelo de response retornado ao enfileirar uma nova execução para
    processamento assíncrono.

    Attributes:
        execucao_id (int): Identificador da execução criada.
        task_id (str): Identificador da tarefa de processamento (Celery).
        status (ExecutionStatus): Estado inicial da execução enfileirada.
    """

    execucao_id: int
    task_id: str
    status: ExecutionStatus
