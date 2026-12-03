from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.agent.execution_log import log_action
from app.dependencies import get_current_user
from app.services.llm_service import LLMError, extract_meeting
from app.services.transcript_parser import TranscriptError, extract_text

router = APIRouter(prefix="/transcripts", tags=["transcripts"])


@router.post("/extract")
def extract(
    file: UploadFile = File(...),
    title: str = Form(""),
    user: dict = Depends(get_current_user),
):
    """Upload a TXT/PDF transcript and get a summary + task list back.
    Nothing is saved yet: the user reviews it first (Milestone 4)."""
    data = file.file.read()

    try:
        text = extract_text(file.filename or "", data)
    except TranscriptError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    try:
        result = extract_meeting(text)
    except LLMError as exc:
        log_action(user, "extract_failed", {"file": file.filename, "error": str(exc)[:300]})
        raise HTTPException(status_code=502, detail=str(exc))

    flagged = sum(1 for t in result.tasks if t.needs_clarification)
    log_action(
        user,
        "extract_tasks",
        {"file": file.filename, "chars": len(text), "tasks": len(result.tasks), "flagged": flagged},
    )

    return {
        "title": title or (file.filename or "Untitled meeting"),
        "filename": file.filename,
        "char_count": len(text),
        "transcript_text": text,
        "extraction": result.model_dump(),
    }