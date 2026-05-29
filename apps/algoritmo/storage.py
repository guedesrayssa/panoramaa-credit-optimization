import os

import boto3
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


def _create_s3_client():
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
