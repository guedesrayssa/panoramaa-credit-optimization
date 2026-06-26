"""Acesso a dados em storage compatível com S3.

Este módulo é responsável por:
- Construir um cliente S3 (boto3) a partir de variáveis de ambiente.
- Ler bases de clientes (CSV/Parquet) armazenadas em buckets, respeitando
  um limite máximo de tamanho de arquivo.
"""

import os

import boto3
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


def _create_s3_client():
    """Cria um cliente S3 (boto3) a partir de variáveis de ambiente.

    Lê endpoint, credenciais, região e flag de SSL das variáveis
    ``STORAGE_*``, permitindo apontar tanto para a AWS quanto para storages
    compatíveis (ex.: MinIO).

    Returns:
        botocore.client.BaseClient: Cliente S3 configurado.
    """
    endpoint_url = os.getenv("STORAGE_ENDPOINT_URL")
    access_key = os.getenv("STORAGE_ACCESS_KEY")
    secret_key = os.getenv("STORAGE_SECRET_KEY")
    region = os.getenv("STORAGE_REGION")
    use_ssl = os.getenv("STORAGE_USE_SSL", "false").lower() == "true"

    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region,
        use_ssl=use_ssl,
    )


def read_dataframe_from_storage(
    bucket: str,
    key: str,
    file_format: str,
    limit: int | None = None,
) -> pd.DataFrame:
    """Lê um arquivo de dados do storage e retorna um DataFrame.

    Infere o formato pela extensão da chave quando não informado, valida o
    tamanho do objeto contra o limite ``UPLOAD_MAX_MB`` antes de baixá-lo
    (evita carregar arquivos grandes em memória) e aplica um limite opcional
    de linhas.

    Args:
        bucket (str): Nome do bucket S3.
        key (str): Chave (caminho) do objeto no bucket.
        file_format (str): Formato esperado ('csv' ou 'parquet'). Se vazio,
            é inferido da extensão de ``key``.
        limit (int | None, optional): Número máximo de linhas a retornar.
            Defaults to None (sem limite).

    Returns:
        pandas.DataFrame: Dados lidos do storage.

    Raises:
        ValueError: Se o arquivo exceder o tamanho máximo permitido ou se o
            formato não for suportado.
    """
    if not file_format:
        file_format = key.split(".")[-1].lower()
    client = _create_s3_client()
    head = client.head_object(Bucket=bucket, Key=key)
    max_mb = int(os.getenv("UPLOAD_MAX_MB", "200"))
    max_bytes = max_mb * 1024 * 1024
    if head.get("ContentLength", 0) > max_bytes:
        raise ValueError(f"Arquivo excede {max_mb} MB.")

    obj = client.get_object(Bucket=bucket, Key=key)
    if file_format == "csv":
        df = pd.read_csv(obj["Body"])
    elif file_format == "parquet":
        data = obj["Body"].read()
        table = pq.read_table(pa.BufferReader(data))
        df = table.to_pandas()
    else:
        raise ValueError("Formato de arquivo nao suportado.")

    if limit:
        df = df.head(int(limit))
    return df
