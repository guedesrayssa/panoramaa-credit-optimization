"""Módulo de schemas Pydantic para upload de arquivos.

Este módulo é responsável por:
- Definir o payload e a resposta de geração de URL pré-assinada (request/response)
- Definir o payload de confirmação de upload (request)
- Representar o estado de um arquivo enviado (response)

Os modelos aqui definidos cobrem os fluxos de request/response do recurso de
uploads, que utiliza URLs pré-assinadas para envio direto ao storage e
posterior validação do arquivo.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

# Estados possíveis do ciclo de vida de um upload.
UploadStatus = Literal["pending", "uploaded", "validated", "rejected"]
# Formatos de arquivo aceitos no upload.
UploadFormat = Literal["csv", "parquet"]


class UploadPresignRequest(BaseModel):
    """Payload de solicitação de URL pré-assinada para upload.

    Modelo de request com os metadados do arquivo a ser enviado, usados para
    gerar a URL pré-assinada.

    Attributes:
        usuario_id (int): Identificador do usuário solicitante.
        file_name (str): Nome do arquivo (entre 1 e 255 caracteres).
        content_type (str): Tipo MIME do arquivo (entre 1 e 120 caracteres).
        size_bytes (int): Tamanho do arquivo em bytes (> 0).
    """

    usuario_id: int
    file_name: str = Field(min_length=1, max_length=255)
    content_type: str = Field(min_length=1, max_length=120)
    size_bytes: int = Field(gt=0)


class UploadPresignResponse(BaseModel):
    """Resposta com a URL pré-assinada para upload.

    Modelo de response que fornece os dados necessários para o cliente enviar
    o arquivo diretamente ao storage.

    Attributes:
        file_id (str): Identificador do arquivo registrado.
        upload_url (str): URL pré-assinada para envio do arquivo.
        storage_bucket (str): Bucket de armazenamento do arquivo.
        storage_key (str): Chave (caminho) do arquivo no storage.
        expires_in (int): Tempo de expiração da URL em segundos.
    """

    file_id: str
    upload_url: str
    storage_bucket: str
    storage_key: str
    expires_in: int


class UploadConfirmRequest(BaseModel):
    """Payload de confirmação de upload.

    Modelo de request usado para confirmar que o arquivo foi enviado ao
    storage, disparando a validação.

    Attributes:
        usuario_id (int): Identificador do usuário solicitante.
        file_id (str): Identificador do arquivo a confirmar.
    """

    usuario_id: int
    file_id: str


class UploadResponse(BaseModel):
    """Representação do estado de um arquivo enviado.

    Modelo de response com os metadados e o estado de validação de um
    arquivo de upload.

    Attributes:
        file_id (str): Identificador do arquivo.
        usuario_id (int): Identificador do usuário dono do arquivo.
        status (UploadStatus): Estado atual do upload.
        file_name (str): Nome do arquivo.
        content_type (str | None): Tipo MIME do arquivo.
        size_bytes (int | None): Tamanho do arquivo em bytes.
        storage_bucket (str): Bucket de armazenamento do arquivo.
        storage_key (str): Chave (caminho) do arquivo no storage.
        file_format (UploadFormat | None): Formato detectado do arquivo.
        validation_error (str | None): Erro de validação, quando rejeitado.
        created_at (datetime): Momento de criação do registro.
        updated_at (datetime): Momento da última atualização do registro.
    """

    file_id: str
    usuario_id: int
    status: UploadStatus
    file_name: str
    content_type: str | None = None
    size_bytes: int | None = None
    storage_bucket: str
    storage_key: str
    file_format: UploadFormat | None = None
    validation_error: str | None = None
    created_at: datetime
    updated_at: datetime
