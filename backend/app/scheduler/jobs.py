from datetime import date

from app.scheduler.db import fetch_open_tasks, mark_reminded
from app.scheduler.overdue import find_overdue, find_reminders_due


def run_check(dry_run: bool = False) -> dict:
    """Find overdue tasks and tasks due soon; mark reminders as sent."""
    tasks = fetch_open_tasks()
    today = date.today()
    overdue = find_overdue(tasks, today)
    due = find_reminders_due(tasks, today)

    for t in due:
        print(f"[REMINDER] {t['title']} | owner: {t.get('owner')} | due {t['deadline']}")
        if not dry_run:
            mark_reminded(t["id"])

    for t in overdue:
        print(f"[OVERDUE]  {t['title']} | owner: {t.get('owner')} | due {t['deadline']}")

    summary = {"checked": len(tasks), "overdue": len(overdue), "reminders": len(due)}
    print(f"[SUMMARY]  {summary}")
    return summary