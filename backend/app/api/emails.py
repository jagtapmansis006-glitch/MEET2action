import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.agent.execution_log import log_action
from app.dependencies import get_current_user
from app.schemas.email_draft import EmailDraft, SendEmailRequest
from app.services.email_draft import draft_followup
from app.services.email_send import EmailError, send_email
from app.services.llm_service import LLMError
from app.services.supabase_rest import rest

router = APIRouter(tags=["emails"])


def _get_meeting(meeting_id: uuid.UUID, token: str) -> dict:
    status, rows = rest(
        "GET",
        "meetings",
        token,
        params={"id": f"eq.{meeting_id}", "select": "id,title,summary"},
    )
    if status != 200:
        raise HTTPException(502, "Could not load the meeting.")
    if not rows:
        raise HTTPException(404, "Meeting not found.")
    return rows[0]


@router.post("/meetings/{meeting_id}/email-draft", response_model=EmailDraft)
def create_draft(meeting_id: uuid.UUID, user: dict = Depends(get_current_user)):
    """Draft a follow-up email. Saves and sends nothing."""
    token = user["token"]
    meeting = _get_meeting(meeting_id, token)

    status, tasks = rest(
        "GET",
        "tasks",
        token,
        params={
            "meeting_id": f"eq.{meeting_id}",
            "select": "title,owner,deadline,priority",
            "order": "created_at.asc",
        },
    )
    if status != 200:
        raise HTTPException(502, "Could not load the tasks.")
    if not tasks:
        raise HTTPException(400, "This meeting has no tasks.")

    try:
        draft = draft_followup(meeting["title"], meeting.get("summary") or "", tasks)
    except LLMError as exc:
        raise HTTPException(502, str(exc))

    log_action(user, "draft_email", {"meeting_id": str(meeting_id), "tasks": len(tasks)})
    return draft


@router.post("/meetings/{meeting_id}/send-email")
def send_followup(
    meeting_id: uuid.UUID, body: SendEmailRequest, user: dict = Depends(get_current_user)
):
    """Send the email. Runs only when the user clicks Send."""
    _get_meeting(meeting_id, user["token"])  # confirms the meeting belongs to this user

    try:
        email_id = send_email(body.to, body.subject, body.body, reply_to=user.get("email"))
    except EmailError as exc:
        log_action(user, "send_email_failed", {"meeting_id": str(meeting_id)})
        raise HTTPException(502, str(exc))

    log_action(
        user,
        "send_email",
        {"meeting_id": str(meeting_id), "recipients": len(body.to), "resend_id": email_id},
    )
    return {"sent": True, "id": email_id}