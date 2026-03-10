import os
from dataclasses import dataclass

@dataclass(frozen=True)
class SharePointConfig:
    tenant_id: str
    client_id: str
    client_secret: str
    hostname: str
    site_path: str
    drive_name: str = "Documents"

    @property
    def site_slug(self) -> str:
        return self.site_path.strip("/").split("/")[-1]

@dataclass(frozen=True)
class S3Config:
    bucket: str
    prefix: str = "documents/sharepoint"
    region: str | None = None

def load_config_from_env() -> tuple[SharePointConfig, S3Config]:
    # Azure/Graph
    tenant_id = os.environ["AZURE_TENANT_ID"]
    client_id = os.environ["OFFICE365_CLIENT_ID"]
    client_secret = os.environ["OFFICE365_CLIENT_SECRET"]

    hostname = os.getenv("SP_HOSTNAME", "cpsps.sharepoint.com")
    site_path = os.getenv("SP_SITE_PATH", "/sites/CPSITDepartment")
    drive_name = os.getenv("SP_DRIVE_NAME", "Documents")

    # S3
    bucket = os.environ["S3_BUCKET"]
    prefix = os.getenv("S3_PREFIX", "documents/sharepoint").rstrip("/")
    region = os.getenv("AWS_DEFAULT_REGION")

    sp = SharePointConfig(
        tenant_id=tenant_id,
        client_id=client_id,
        client_secret=client_secret,
        hostname=hostname,
        site_path=site_path,
        drive_name=drive_name,
    )
    s3 = S3Config(bucket=bucket, prefix=prefix, region=region)
    return sp, s3
