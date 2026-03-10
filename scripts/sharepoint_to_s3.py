import os
from dotenv import load_dotenv

from connect_sharepoint_rag.config import load_config_from_env
from connect_sharepoint_rag.graph import (
    get_graph_token, resolve_site_id, list_drives, list_children_paged, download_item_stream
)
from connect_sharepoint_rag.s3_utils import s3_client, safe_part, exists_same_size, make_key

ALLOWED_EXTS = {".pdf", ".docx"}
MAX_MB = int(os.getenv("MAX_MB", "50"))
MAX_BYTES = MAX_MB * 1024 * 1024

def allowed(name: str) -> bool:
    return os.path.splitext(name.lower())[1] in ALLOWED_EXTS

def walk_and_upload(drive_id: str, headers: dict, s3, bucket: str, prefix: str, site_slug: str, drive_slug: str, item_id="root", rel_folder=""):
    for it in list_children_paged(drive_id, item_id, headers):
        if "folder" in it:
            sub = f"{rel_folder}/{safe_part(it['name'])}".strip("/")
            walk_and_upload(drive_id, headers, s3, bucket, prefix, site_slug, drive_slug, it["id"], sub)
        elif "file" in it and allowed(it["name"]):
            name = safe_part(it["name"])
            size = it.get("size")
            if size is not None and size > MAX_BYTES:
                print(f"skip (>{MAX_MB}MB): {rel_folder}/{name} ({size/1024/1024:.1f} MB)")
                continue

            key = make_key(prefix, site_slug, drive_slug, rel_folder, name)
            if exists_same_size(s3, bucket, key, size):
                print(f"skip (exists): s3://{bucket}/{key}")
                continue

            r = download_item_stream(drive_id, it["id"], headers)
            try:
                s3.upload_fileobj(r.raw, bucket, key)
            finally:
                r.close()
            print(f"uploaded: s3://{bucket}/{key}")

def main():
    load_dotenv()  # loads .env if present
    sp, s3cfg = load_config_from_env()

    token = get_graph_token(sp.tenant_id, sp.client_id, sp.client_secret)
    headers = {"Authorization": f"Bearer {token}"}

    site_id = resolve_site_id(sp.hostname, sp.site_path, headers)
    drives = list_drives(site_id, headers)
    drive = next((d for d in drives if d["name"].strip().lower() == sp.drive_name.lower()), None)
    if not drive:
        raise SystemExit(f"Drive '{sp.drive_name}' not found. Available: {[d['name'] for d in drives]}")

    drive_id = drive["id"]
    drive_slug = safe_part(drive["name"])

    s3 = s3_client(s3cfg.region)

    walk_and_upload(
        drive_id=drive_id,
        headers=headers,
        s3=s3,
        bucket=s3cfg.bucket,
        prefix=s3cfg.prefix,
        site_slug=sp.site_slug,
        drive_slug=drive_slug,
    )

if __name__ == "__main__":
    main()
