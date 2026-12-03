from datetime import date, timedelta
from typing import Optional


def _parse_deadline(value) -> Optional[date]:
    """Return a date from an ISO string like '2026-12-05', or None."""
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def find_overdue(tasks: list[dict], today: Optional[date] = None) -> list[dict]:
    """Tasks with a deadline before today that are not done."""
    today = today or date.today()
    result = []
    for t in tasks:
        if t.get("status") == "done":
            continue
        d = _parse_deadline(t.get("deadline"))
        if d is not None and d < today:
            result.append(t)
    return result


def find_reminders_due(
    tasks: list[dict], today: Optional[date] = None, days_ahead: int = 1
) -> list[dict]:
    """Tasks due today or within days_ahead, not done, not yet reminded."""
    today = today or date.today()
    limit = today + timedelta(days=days_ahead)
    result = []
    for t in tasks:
        if t.get("status") == "done" or t.get("reminded_at"):
            continue
        d = _parse_deadline(t.get("deadline"))
        if d is not None and today <= d <= limit:
            result.append(t)
    return result