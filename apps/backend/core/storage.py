import boto3
from botocore.client import Config

from apps.backend.core.config import Settings


def create_s3_client(settings: Settings, endpoint_url: str | None = None):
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
