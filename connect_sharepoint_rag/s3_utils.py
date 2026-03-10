import os
import boto3
from botocore.exceptions import ClientError

def safe_part(name: str) -> str:
    return (
        name.replace("\\", "/")
            .replace(":", "_")
            .replace("|", "_")
            .replace("/", "_")
    )

def s3_client(region: str | None = None):
    # Uses ~/.aws/credentials automatically (as you confirmed)
    return boto3.client("s3", region_name=region) if region else boto3.client("s3")

def head_bucket(s3, bucket: str) -> None:
    s3.head_bucket(Bucket=bucket)

def exists_same_size(s3, bucket: str, key: str, expected_size: int | None) -> bool:
    try:
        head = s3.head_object(Bucket=bucket, Key=key)
        if expected_size is None:
            return True
        return head.get("ContentLength") == expected_size
    except ClientError as e:
        code = e.response.get("Error", {}).get("Code")
        if code in ("404", "NoSuchKey", "NotFound"):
            return False
        raise

def make_key(prefix: str, site_slug: str, drive_slug: str, rel_folder: str, filename: str) -> str:
    rel_folder = rel_folder.strip("/")
    base = f"{prefix.rstrip('/')}/{site_slug}/{drive_slug}"
    if rel_folder:
        return f"{base}/{rel_folder}/{filename}"
    return f"{base}/{filename}"
