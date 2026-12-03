import httpx

from app.config import settings


def insert_row(table: str, row: dict, user_token: str) -> bool:
    """Insert a row using the USER'S token, so Row Level Security applies."""
    try:
        resp = httpx.post(
            f"{settings.supabase_url}/rest/v1/{table}",
            headers={
                "apikey": settings.supabase_anon_key,
                "Authorization": f"Bearer {user_token}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal",
            },
            json=row,
            timeout=10,
        )
        return resp.status_code in (200, 201, 204)
    except httpx.HTTPError:
        return False