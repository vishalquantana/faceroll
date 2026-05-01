from __future__ import annotations

from typing import Optional

from app.config import settings


def _get_client():
    """Return a boto3 S3 client, or None if S3 is not configured."""
    if not settings.S3_BUCKET:
        return None
    import boto3
    return boto3.client(
        "s3",
        aws_access_key_id=settings.S3_ACCESS_KEY or None,
        aws_secret_access_key=settings.S3_SECRET_KEY or None,
        region_name=settings.S3_REGION,
    )


def upload_file(local_path: str, s3_key: str, content_type: Optional[str] = None) -> bool:
    """Upload a local file to S3.

    Returns True on success, False if S3 is not configured (local dev mode)
    or if an error occurs.
    """
    client = _get_client()
    if client is None:
        return False
    try:
        extra_args = {}
        if content_type:
            extra_args["ContentType"] = content_type
        client.upload_file(local_path, settings.S3_BUCKET, s3_key, ExtraArgs=extra_args or None)
        return True
    except Exception:
        return False


def download_file(s3_key: str, local_path: str) -> bool:
    """Download an S3 object to a local path.

    Returns True on success, False if S3 is not configured or an error occurs.
    """
    client = _get_client()
    if client is None:
        return False
    try:
        client.download_file(settings.S3_BUCKET, s3_key, local_path)
        return True
    except Exception:
        return False


def generate_presigned_url(s3_key: str, expires_in: int = 3600) -> Optional[str]:
    """Return a pre-signed URL for the given S3 object.

    Returns None if S3 is not configured or an error occurs.
    """
    client = _get_client()
    if client is None:
        return None
    try:
        url = client.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.S3_BUCKET, "Key": s3_key},
            ExpiresIn=expires_in,
        )
        return url
    except Exception:
        return None
