from urllib.parse import quote

import httpx

from backend.app.core.config import settings


BUCKET_NAME = "claimpilot-documents"
REQUEST_TIMEOUT = 30.0


class SupabaseStorageError(RuntimeError):
    pass


def _configuration():
    base_url = settings.SUPABASE_URL.rstrip("/")
    api_key = settings.SUPABASE_PUBLISHABLE_KEY

    if not base_url or not api_key:
        raise SupabaseStorageError(
            "Supabase Storage is not configured."
        )

    return base_url, api_key


def _headers(access_token: str, api_key: str):
    if not access_token:
        raise SupabaseStorageError(
            "An authenticated user token is required."
        )

    return {
        "apikey": api_key,
        "Authorization": f"Bearer {access_token}",
    }


def _object_url(base_url: str, object_path: str, operation: str):
    encoded_path = quote(object_path, safe="/")
    return (
        f"{base_url}/storage/v1/object/"
        f"{operation}/{BUCKET_NAME}/{encoded_path}"
    )


async def upload_object(
    object_path: str,
    content: bytes,
    content_type: str,
    access_token: str,
):
    base_url, api_key = _configuration()
    headers = _headers(access_token, api_key)
    headers["Content-Type"] = content_type
    headers["x-upsert"] = "false"

    url = (
        f"{base_url}/storage/v1/object/"
        f"{BUCKET_NAME}/{quote(object_path, safe='/')}"
    )

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.post(
                url,
                headers=headers,
                content=content,
            )
            response.raise_for_status()
    except httpx.HTTPError as error:
        raise SupabaseStorageError(
            "Supabase Storage upload failed."
        ) from error

    return True


async def create_signed_url(
    object_path: str,
    access_token: str,
    expires_in: int = 60,
):
    base_url, api_key = _configuration()
    headers = _headers(access_token, api_key)
    headers["Content-Type"] = "application/json"

    url = (
        f"{base_url}/storage/v1/object/sign/"
        f"{BUCKET_NAME}/{quote(object_path, safe='/')}"
    )

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.post(
                url,
                headers=headers,
                json={"expiresIn": expires_in},
            )
            response.raise_for_status()
            payload = response.json()
    except (httpx.HTTPError, ValueError) as error:
        raise SupabaseStorageError(
            "Unable to create a private document link."
        ) from error

    signed_path = payload.get("signedURL") or payload.get("signedUrl")

    if not signed_path:
        raise SupabaseStorageError(
            "Supabase Storage did not return a signed URL."
        )

    if signed_path.startswith("http://") or signed_path.startswith("https://"):
        return signed_path

    return f"{base_url}/storage/v1{signed_path}"


async def delete_object(
    object_path: str,
    access_token: str,
):
    base_url, api_key = _configuration()
    headers = _headers(access_token, api_key)

    url = (
        f"{base_url}/storage/v1/object/"
        f"{BUCKET_NAME}/{quote(object_path, safe='/')}"
    )

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.delete(url, headers=headers)
            response.raise_for_status()
    except httpx.HTTPError as error:
        raise SupabaseStorageError(
            "Supabase Storage cleanup failed."
        ) from error

    return True
