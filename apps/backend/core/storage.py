"""Módulo de integração com armazenamento em nuvem (S3/MinIO).

Fornece funções para criar cliente S3 e gerar URLs pré-assinadas
para upload e download de arquivos.

Exemplo de uso:
    >>> from storage import generate_presigned_put_url
    >>> settings = get_settings()
    >>> url = generate_presigned_put_url(settings, 'bucket', 'file.csv', 'text/csv')
"""

import boto3
from botocore.client import Config

from apps.backend.core.config import Settings


def create_s3_client(settings: Settings, endpoint_url: str | None = None):
    """Cria cliente boto3 para S3/MinIO.

    Args:
        settings (Settings): Configurações com credenciais S3.
        endpoint_url (str, optional): URL customizada de endpoint. Se None, usa de settings.

    Returns:
        boto3.client: Cliente S3 configurado.
    """
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url or settings.storage_endpoint_url,
        aws_access_key_id=settings.storage_access_key,
        aws_secret_access_key=settings.storage_secret_key,
        region_name=settings.storage_region,
        use_ssl=settings.storage_use_ssl,
        config=Config(signature_version="s3v4"),
    )


def generate_presigned_put_url(
    settings: Settings,
    bucket: str,
    key: str,
    content_type: str,
) -> str:
    """Gera URL pré-assinada para upload de arquivo para S3/MinIO.

    URL é válida por `presign_expiration_seconds` segundos.

    Args:
        settings (Settings): Configurações com credenciais S3.
        bucket (str): Nome do bucket.
        key (str): Caminho/chave do objeto no bucket.
        content_type (str): Tipo MIME do arquivo (ex: 'text/csv').

    Returns:
        str: URL pré-assinada para upload.

    Example:
        >>> url = generate_presigned_put_url(settings, 'dados', 'upload/dados.csv', 'text/csv')
        >>> # Cliente envia PUT request para URL com arquivo no body
    """
    endpoint = settings.storage_public_endpoint_url or settings.storage_endpoint_url
    client = create_s3_client(settings, endpoint_url=endpoint)
    return client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": bucket,
            "Key": key,
            "ContentType": content_type,
        },
        ExpiresIn=settings.presign_expiration_seconds,
    )
