import httpx

from app.config import settings


class EmailError(Exception):
    pass


def send_email(to: list[str], subject: str, body: str, reply_to: str | None = None) -> str:
    """Send a plain-text email through Resend. Returns the Resend email id."""
    if not settings.resend_api_key:
        raise EmailError("RESEND_API_KEY is not set in backend/.env")

    payload = {"from": settings.email_from, "to": to, "subject": subject, "text": body}
    if reply_to:
        payload["reply_to"] = reply_to

    try:
        resp = httpx.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {settings.resend_api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=20,
        )
    except httpx.HTTPError as exc:
        raise EmailError(f"Could not reach Resend: {exc}")

    try:
        data = resp.json()
    except ValueError:
        data = {}

    if resp.status_code not in (200, 201):
        raise EmailError(data.get("message") or f"Resend error (HTTP {resp.status_code})")
    return data.get("id", "")