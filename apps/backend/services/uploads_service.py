"""Módulo de serviço de uploads de arquivos.

Este módulo é responsável por:
- Gerar URLs pré-assinadas (presigned PUT) para upload direto ao storage S3
- Validar tamanho, extensão e formato dos arquivos enviados
- Confirmar o upload, inspecionando o objeto e detectando seu formato real
- Registrar o ciclo de vida do upload (pendente, enviado, validado, rejeitado)

Exemplo de uso:
    >>> service = UploadsService(settings, repo)
    >>> presign = await service.create_presign(usuario_id=1, file_name="dados.csv",
    ...                                         content_type="text/csv", size_bytes=1024)
"""

import asyncio
import os
import uuid

from fastapi import HTTPException, status

from apps.backend.core.config import Settings
from apps.backend.core.storage import create_s3_client, generate_presigned_put_url
from apps.backend.repositories.uploads_repository import UploadsRepository


class UploadsService:
    """Coordena o fluxo de upload de arquivos para o storage S3.

    Esta classe é responsável por emitir URLs pré-assinadas, validar
    restrições de tamanho/extensão/formato e confirmar a integridade do
    objeto enviado antes de marcá-lo como validado. As operações de I/O com o
    storage são executadas em threads para não bloquear o event loop.

    Attributes:
        settings (Settings): Configurações da aplicação, incluindo
            credenciais e limites de storage.
        repo (UploadsRepository): Repositório de persistência dos metadados
            de upload.
    """

    def __init__(self, settings: Settings, repo: UploadsRepository):
        """Inicializa o serviço com configurações e repositório.

        Args:
            settings (Settings): Configurações da aplicação (storage, limites).
            repo (UploadsRepository): Repositório de metadados de upload.
        """
        self.settings = settings
        self.repo = repo

    async def create_presign(
        self,
        usuario_id: int,
        file_name: str,
        content_type: str,
        size_bytes: int,
    ) -> dict:
        """Cria um registro pendente e gera URL pré-assinada de upload.

        Valida a configuração do storage, o tamanho e a extensão do arquivo,
        gera identificadores e a chave de armazenamento, registra o upload
        como pendente e gera a URL pré-assinada (PUT) para envio direto ao
        bucket.

        Args:
            usuario_id (int): ID do usuário que envia o arquivo.
            file_name (str): Nome original do arquivo (usado para extrair a
                extensão).
            content_type (str): Tipo MIME declarado do arquivo.
            size_bytes (int): Tamanho declarado do arquivo em bytes.

        Returns:
            dict: Dados do presign com 'file_id', 'upload_url',
            'storage_bucket', 'storage_key' e 'expires_in'.

        Raises:
            HTTPException: 400 se tamanho ou extensão forem inválidos; 413 se
                o arquivo exceder o limite; 500 se o storage não estiver
                configurado.
        """
        self._ensure_storage_config()
        try:
            self._validate_size(size_bytes)
        except HTTPException as exc:
            await self.repo.mark_rejected(file_id, exc.detail)
            raise
        file_ext = self._extract_ext(file_name)
        self._validate_extension(file_ext)

        file_id = str(uuid.uuid4())
        storage_key = f"uploads/{usuario_id}/{file_id}.{file_ext}"
        storage_bucket = self._get_bucket()

        await self.repo.create_pending(
            file_id=file_id,
            usuario_id=usuario_id,
            file_name=file_name,
            content_type=content_type,
            size_bytes=size_bytes,
            storage_bucket=storage_bucket,
            storage_key=storage_key,
        )

        upload_url = await asyncio.to_thread(
            generate_presigned_put_url,
            self.settings,
            storage_bucket,
            storage_key,
            content_type,
        )
        return {
            "file_id": file_id,
            "upload_url": upload_url,
            "storage_bucket": storage_bucket,
            "storage_key": storage_key,
            "expires_in": self.settings.presign_expiration_seconds,
        }

    async def confirm_and_validate(self, usuario_id: int, file_id: str) -> dict:
        """Confirma o upload e valida o conteúdo do objeto no storage.

        Recupera os metadados do upload, inspeciona o objeto no storage
        (HEAD) para obter tamanho e tipo, lê um prefixo do conteúdo para
        detectar o formato real e marca o upload como validado ou rejeitado
        conforme os formatos permitidos.

        Args:
            usuario_id (int): ID do usuário dono do upload.
            file_id (str): Identificador do upload a confirmar.

        Returns:
            dict: Registro do upload validado.

        Raises:
            HTTPException: 404 se o upload não existir; 400 se o tamanho for
                inválido ou o formato detectado não for permitido; 500 se o
                storage não estiver configurado.
        """
        upload = await self.repo.get_for_user(file_id, usuario_id)
        if not upload:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Upload nao encontrado.")

        self._ensure_storage_config()

        client = create_s3_client(self.settings)

        head = await asyncio.to_thread(
            client.head_object,
            Bucket=upload["storage_bucket"],
            Key=upload["storage_key"],
        )
        size_bytes = head.get("ContentLength")
        content_type = head.get("ContentType")

        self._validate_size(size_bytes)
        await self.repo.mark_uploaded(file_id, content_type, size_bytes)

        sample = await asyncio.to_thread(
            _read_object_prefix,
            client,
            upload["storage_bucket"],
            upload["storage_key"],
            4096,
        )

        detected_format = _detect_format(sample)
        allowed = {ext.lower() for ext in self.settings.upload_allowed_types}
        if detected_format not in allowed:
            rejected = await self.repo.mark_rejected(
                file_id,
                "Formato invalido. Apenas CSV ou Parquet sao aceitos.",
            )
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=rejected["validation_error"])

        validated = await self.repo.mark_validated(file_id, detected_format)
        return validated

    def _validate_size(self, size_bytes: int | None) -> None:
        """Valida o tamanho do arquivo contra o limite configurado.

        Args:
            size_bytes (int | None): Tamanho do arquivo em bytes; None indica
                tamanho não informado.

        Returns:
            None: Não retorna valor; apenas valida.

        Raises:
            HTTPException: 400 se o tamanho não for informado; 413 se exceder
                o limite máximo configurado em upload_max_mb.
        """
        if size_bytes is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tamanho do arquivo nao informado.")
        max_bytes = self.settings.upload_max_mb * 1024 * 1024
        if size_bytes > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Arquivo excede {self.settings.upload_max_mb} MB.",
            )

    def _validate_extension(self, ext: str) -> None:
        """Valida a extensão do arquivo contra os tipos permitidos.

        Args:
            ext (str): Extensão do arquivo, sem o ponto e em minúsculas.

        Returns:
            None: Não retorna valor; apenas valida.

        Raises:
            HTTPException: 400 se a extensão não estiver entre os tipos
                permitidos (CSV ou Parquet).
        """
        allowed = {ext.lower() for ext in self.settings.upload_allowed_types}
        if ext not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Extensao invalida. Apenas CSV ou Parquet sao aceitos.",
            )

    def _extract_ext(self, file_name: str) -> str:
        """Extrai a extensão de um nome de arquivo.

        Args:
            file_name (str): Nome do arquivo.

        Returns:
            str: Extensão em minúsculas, sem o ponto inicial (ex: 'csv').
        """
        return os.path.splitext(file_name)[1].lower().lstrip(".")

    def _get_bucket(self) -> str:
        """Retorna o bucket de storage configurado.

        Returns:
            str: Nome do bucket de armazenamento.

        Raises:
            HTTPException: 500 se STORAGE_BUCKET não estiver configurado.
        """
        if not self.settings.storage_bucket:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="STORAGE_BUCKET nao configurado.",
            )
        return self.settings.storage_bucket

    def _ensure_storage_config(self) -> None:
        """Garante que as credenciais e o endpoint do storage estão definidos.

        Returns:
            None: Não retorna valor; apenas valida.

        Raises:
            HTTPException: 500 se as credenciais (access/secret key) ou o
                endpoint (STORAGE_ENDPOINT_URL) não estiverem configurados.
        """
        if not self.settings.storage_access_key or not self.settings.storage_secret_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Credenciais do storage nao configuradas.",
            )
        if not self.settings.storage_endpoint_url:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="STORAGE_ENDPOINT_URL nao configurado.",
            )


def _read_object_prefix(client, bucket: str, key: str, size: int) -> bytes:
    """Lê os primeiros bytes de um objeto no storage S3.

    Usa um cabeçalho Range para baixar apenas o prefixo necessário à
    detecção de formato, evitando o download do objeto inteiro.

    Args:
        client: Cliente S3 (boto3) já configurado.
        bucket (str): Nome do bucket onde o objeto reside.
        key (str): Chave (caminho) do objeto no bucket.
        size (int): Número de bytes a ler a partir do início.

    Returns:
        bytes: Os primeiros `size` bytes do objeto.
    """
    obj = client.get_object(Bucket=bucket, Key=key, Range=f"bytes=0-{size - 1}")
    return obj["Body"].read()


def _detect_format(sample: bytes) -> str:
    """Detecta o formato de um arquivo a partir de uma amostra de bytes.

    Inspeciona assinaturas binárias (magic bytes) para PNG e Parquet e, na
    ausência delas, avalia se o conteúdo é texto majoritariamente imprimível
    com delimitadores típicos de CSV.

    Args:
        sample (bytes): Prefixo do conteúdo do arquivo.

    Returns:
        str: Formato detectado: 'png', 'parquet', 'csv' ou 'unknown'.
    """
    if sample.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if sample.startswith(b"PAR1"):
        return "parquet"

    text = sample.decode("utf-8", errors="ignore")
    if not text:
        return "unknown"

    printable = sum(1 for ch in text if ch.isprintable())
    if printable / max(len(text), 1) < 0.9:
        return "unknown"

    if "," in text or ";" in text or "\n" in text:
        return "csv"

    return "unknown"
