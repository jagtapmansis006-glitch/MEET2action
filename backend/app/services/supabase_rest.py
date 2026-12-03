import httpx

from app.config import settings


def rest(method: str, path: str, token: str, *, json=None, params=None, prefer: str | None = None):
    """Call Supabase's REST API with the USER'S token, so Row Level Security applies.
    Returns (status_code, data). status_code 0 means the request could not be sent."""
    headers = {
        "apikey": settings.supabase_anon_key,
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    if prefer:
        headers["Prefer"] = prefer

    try:
        resp = httpx.request(
            method,
            f"{settings.supabase_url}/rest/v1/{path}",
            headers=headers,
            json=json,
            params=params,
            timeout=15,
        )
    except httpx.HTTPError:
        return 0, None

    try:
        data = resp.json() if resp.content else None
    except ValueError:
        data = None
    return resp.status_code, data


def insert_row(table: str, row: dict, user_token: str) -> bool:
    status, _ = rest("POST", table, user_token, json=row, prefer="return=minimal")
    return status in (200, 201, 204)