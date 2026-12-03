from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler

from app.scheduler.jobs import run_check

scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


def _safe_check() -> None:
    """A failed check must never crash the server."""
    try:
        run_check()
    except Exception as e:
        print(f"[SCHEDULER] check failed: {e}")


def start_scheduler() -> None:
    if scheduler.running:
        return
    scheduler.add_job(
        _safe_check,
        "interval",
        hours=1,
        id="task_check",
        replace_existing=True,
        next_run_time=datetime.now() + timedelta(seconds=15),
    )
    scheduler.start()
    print("[SCHEDULER] started")


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        print("[SCHEDULER] stopped")