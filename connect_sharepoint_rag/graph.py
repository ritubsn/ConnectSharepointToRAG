import msal
import requests
from typing import Iterator

def get_graph_token(tenant_id: str, client_id: str, client_secret: str) -> str:
    app = msal.ConfidentialClientApplication(
        client_id,
        authority=f"https://login.microsoftonline.com/{tenant_id}",
        client_credential=client_secret,
    )
    result = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
    if "access_token" not in result:
        raise RuntimeError(result)
    return result["access_token"]

def graph_get(url: str, headers: dict) -> dict:
    r = requests.get(url, headers=headers)
    r.raise_for_status()
    return r.json()

def resolve_site_id(hostname: str, site_path: str, headers: dict) -> str:
    site = graph_get(f"https://graph.microsoft.com/v1.0/sites/{hostname}:{site_path}", headers)
    return site["id"]

def list_drives(site_id: str, headers: dict) -> list[dict]:
    return graph_get(f"https://graph.microsoft.com/v1.0/sites/{site_id}/drives", headers)["value"]

def list_children_paged(drive_id: str, item_id: str, headers: dict) -> Iterator[dict]:
    if item_id == "root":
        url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root/children"
    else:
        url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/items/{item_id}/children"

    while url:
        js = graph_get(url, headers)
        for it in js.get("value", []):
            yield it
        url = js.get("@odata.nextLink")

def download_item_stream(drive_id: str, item_id: str, headers: dict):
    # returns a requests.Response (stream=True) to be consumed by caller
    import requests
    url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/items/{item_id}/content"
    r = requests.get(url, headers=headers, stream=True)
    r.raise_for_status()
    return r
