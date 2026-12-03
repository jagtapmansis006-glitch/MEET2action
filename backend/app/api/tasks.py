import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from app.agent.execution_log import log_action
from app.dependencies import get_current_user
from app.schemas.task import ConfirmRequest, TaskUpdate
from app.services.supabase_rest import rest

router = APIRouter(tags=["tasks"])
OK = (200, 201)


@router.post("/meetings/confirm")
def confirm_meeting(body: ConfirmRequest, user: dict = Depends(get_current_user)):
    """Save a meeting and the tasks the user reviewed and approved."""
    token = user["token"]

    status, rows = rest(
        "POST",
        "meetings",
        token,
        json={
            "title": body.title,
            "transcript_text": body.transcript_text,
            "summary": body.summary,
        },
        prefer="return=representation",
    )
    if status not in OK or not rows:
        raise HTTPException(502, "Could not save the meeting.")
    meeting_id = rows[0]["id"]

    task_rows = [{**t.model_dump(), "meeting_id": meeting_id} for t in body.tasks]
    status, saved = rest("POST", "tasks", token, json=task_rows, prefer="return=representation")
    if status not in OK or saved is None:
        # roll back the meeting so we never keep a meeting with no tasks
        rest("DELETE", "meetings", token, params={"id": f"eq.{meeting_id}"})
        raise HTTPException(502, "Could not save the tasks.")

    log_action(user, "confirm_tasks", {"meeting_id": meeting_id, "tasks_saved": len(saved)})
    return {"meeting_id": meeting_id, "tasks_saved": len(saved)}


@router.get("/tasks")
def list_tasks(user: dict = Depends(get_current_user)):
    status, data = rest(
        "GET",
        "tasks",
        user["token"],
        params={"select": "*,meetings(title)", "order": "created_at.desc"},
    )
    if status != 200:
        raise HTTPException(502, "Could not load tasks.")
    return data


@router.patch("/tasks/{task_id}")
def update_task(task_id: uuid.UUID, body: TaskUpdate, user: dict = Depends(get_current_user)):
    changes = {
        k: v
        for k, v in body.model_dump(exclude_unset=True).items()
        if v is not None or k in ("owner", "deadline", "description")
    }
    if not changes:
        raise HTTPException(400, "Nothing to update.")
    changes["updated_at"] = datetime.now(timezone.utc).isoformat()

    status, rows = rest(
        "PATCH",
        "tasks",
        user["token"],
        json=changes,
        params={"id": f"eq.{task_id}"},
        prefer="return=representation",
    )
    if status not in OK:
        raise HTTPException(502, "Could not update the task.")
    if not rows:
        raise HTTPException(404, "Task not found.")

    log_action(user, "update_task", {"task_id": str(task_id), "changes": list(changes.keys())})
    return rows[0]


@router.delete("/tasks/{task_id}")
def delete_task(task_id: uuid.UUID, user: dict = Depends(get_current_user)):
    status, rows = rest(
        "DELETE",
        "tasks",
        user["token"],
        params={"id": f"eq.{task_id}"},
        prefer="return=representation",
    )
    if status not in OK:
        raise HTTPException(502, "Could not delete the task.")
    if not rows:
        raise HTTPException(404, "Task not found.")

    log_action(user, "delete_task", {"task_id": str(task_id)})
    return {"deleted": str(task_id)}