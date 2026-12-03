from datetime import datetime, timezone

import httpx

from app.config import settings


def _headers() -> dict:
    key = settings.supabase_service_role_key
    h = {"apikey": key, "Content-Type": "application/json"}
    # Legacy service_role keys are JWTs; new secret keys are not.
    if key.startswith("eyJ"):
        h["Authorization"] = f"Bearer {key}"
    return h


def _base() -> str:
    return f"{settings.supabase_url}/rest/v1"


def fetch_open_tasks() -> list[dict]:
    """All tasks that are not done, across all users."""
    r = httpx.get(
        f"{_base()}/tasks",
        headers=_headers(),
        params={
            "status": "neq.done",
            "select": "id,user_id,title,owner,deadline,status,reminded_at",
        },
        timeout=15,
    )
    r.raise_for_status()
    return r.json()


def mark_reminded(task_id: str) -> None:
    """Set reminded_at so the same reminder is never sent twice."""
    r = httpx.patch(
        f"{_base()}/tasks",
        headers=_headers(),
        params={"id": f"eq.{task_id}"},
        json={"reminded_at": datetime.now(timezone.utc).isoformat()},
        timeout=15,
    )
    r.raise_for_status()