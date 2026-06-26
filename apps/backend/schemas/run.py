"""Módulo de schemas Pydantic para o fluxo de execução (run).

Este módulo é responsável por:
- Definir o payload de início de um run de otimização (request)
- Representar o status de um run, incluindo dados de upload pré-assinado
- Definir o payload de confirmação de um run após o upload

Os modelos aqui definidos cobrem os fluxos de request/response do recurso de
run, que orquestra o envio opcional de arquivo e o disparo da otimização.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field


class RunStartRequest(BaseModel):
    """Payload de início de um run de otimização.

    Modelo de request com os dados necessários para iniciar um run, podendo
    incluir metadados de um arquivo a ser enviado.

    Attributes:
        usuario_id (int): Identificador do usuário solicitante.
        dataset (Literal["mock", "file"]): Origem dos dados de entrada.
        parametros (dict[str, Any]): Parâmetros de otimização. Padrão é
            dicionário vazio.
        base_origem (str | None): Origem da base de dados (até 255 caracteres).
        base_hash (str | None): Hash de identificação da base (até 64
            caracteres).
        file_name (str | None): Nome do arquivo de entrada (até 255
            caracteres).
        content_type (str | None): Tipo MIME do arquivo (até 120 caracteres).
        size_bytes (int | None): Tamanho do arquivo em bytes (> 0).
    """

    usuario_id: int
    dataset: Literal["mock", "file"]
    solver: Literal["bounded_simplex", "or_tools"] = "bounded_simplex"
    parametros: dict[str, Any] = Field(default_factory=dict)
    base_origem: str | None = Field(default=None, max_length=255)
    base_hash: str | None = Field(default=None, max_length=64)

    file_name: str | None = Field(default=None, max_length=255)
    content_type: str | None = Field(default=None, max_length=120)
    size_bytes: int | None = Field(default=None, gt=0)


class RunStatusResponse(BaseModel):
    """Resposta de status de um run.

    Modelo de response que descreve o estado atual de um run e, quando
    aplicável, os dados de upload pré-assinado para envio do arquivo.

    Attributes:
        run_id (str | None): Identificador do run.
        execucao_id (int | None): Identificador da execução associada.
        status (str): Estado atual do run.
        presigned_url (str | None): URL pré-assinada para upload do arquivo.
        storage_bucket (str | None): Bucket de armazenamento do arquivo.
        storage_key (str | None): Chave (caminho) do arquivo no storage.
        expires_in (int | None): Tempo de expiração da URL em segundos.
    """

    run_id: str | None = None
    execucao_id: int | None = None
    status: str
    presigned_url: str | None = None
    storage_bucket: str | None = None
    storage_key: str | None = None
    expires_in: int | None = None


class RunConfirmRequest(BaseModel):
    """Payload de confirmação de um run.

    Modelo de request usado para confirmar um run após a conclusão do upload
    do arquivo, disparando o processamento.

    Attributes:
        usuario_id (int): Identificador do usuário solicitante.
        run_id (str): Identificador do run a confirmar.
        parametros (dict[str, Any]): Parâmetros de otimização. Padrão é
            dicionário vazio.
        base_origem (str | None): Origem da base de dados (até 255 caracteres).
        base_hash (str | None): Hash de identificação da base (até 64
            caracteres).
    """

    usuario_id: int
    run_id: str
    parametros: dict[str, Any] = Field(default_factory=dict)
    base_origem: str | None = Field(default=None, max_length=255)
    base_hash: str | None = Field(default=None, max_length=64)
