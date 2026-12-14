"""Server-only client. No redirects or credentials forwarded to other origins."""
from urllib.parse import quote

import httpx
from fastapi import HTTPException

from app.config import settings


def request(method, path, *, admin=False, token=None, headers=None, **kwargs):
    key = settings.SUPABASE_SERVICE_ROLE_KEY if admin else settings.SUPABASE_ANON_KEY
    auth = {"apikey": key}
    if token:
        auth["Authorization"] = f"Bearer {token}"
    elif key.startswith("eyJ"):
        auth["Authorization"] = f"Bearer {key}"
    try:
        return httpx.request(method, settings.SUPABASE_URL.rstrip("/") + path,
                             headers={**auth, **(headers or {})}, timeout=60, **kwargs)
    except httpx.HTTPError:
        raise HTTPException(503, "Service Supabase temporairement indisponible.") from None


def storage(method, path, **kwargs):
    response = request(method, "/storage/v1/" + path, admin=True, **kwargs)
    if not response.is_success:
        raise HTTPException(502, f"Erreur de stockage Supabase ({response.status_code}).")
    return response


def object_key(path, bucket):
    if not path.startswith(bucket + "/") or any(p in ("", ".", "..") for p in path.split("/")) or "\\" in path:
        raise HTTPException(400, "Chemin de stockage non valide.")
    return quote(path, safe="/")


def upload(path, data, mime):
    storage("POST", "object/" + quote(path, safe="/"), content=data,
            headers={"Content-Type": mime, "x-upsert": "false"})


def read(path, bucket):
    return storage("GET", "object/authenticated/" + object_key(path, bucket)).content


def signed_url(path, bucket, seconds=120):
    data = storage("POST", "object/sign/" + object_key(path, bucket),
                   json={"expiresIn": seconds}).json()
    return settings.SUPABASE_URL.rstrip("/") + "/storage/v1" + data["signedURL"]
