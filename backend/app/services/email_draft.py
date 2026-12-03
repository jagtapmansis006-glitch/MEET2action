import time

from app.config import settings
from app.schemas.email_draft import EmailDraft
from app.services.llm_service import LLMError

SYSTEM_PROMPT = """You write short, professional follow-up emails after a meeting.

STRICT RULES:
1. Use ONLY the meeting title, summary and task list you are given.
2. NEVER invent names, dates, deadlines, numbers or commitments.
3. If a task has no owner, write "owner to be confirmed". If it has no deadline, write "deadline to be confirmed".
4. Do not greet anyone by name. Start with "Hi all,".
5. Keep the body under 200 words: one short intro line, then the action items as a list, then one closing line.
6. End with "Best regards," and nothing after it. Do not invent a sender name.
7. subject: one line, under 100 characters, based on the meeting title.
"""


def _task_line(task: dict) -> str:
    owner = task.get("owner") or "owner to be confirmed"
    deadline = task.get("deadline") or "deadline to be confirmed"
    priority = task.get("priority") or "medium"
    return f"- {task.get('title', '')} | owner: {owner} | deadline: {deadline} | priority: {priority}"


def _clean(draft: EmailDraft) -> EmailDraft:
    subject = " ".join(draft.subject.split())[:200]
    body = draft.body.strip()[:10000]
    if not subject or not body:
        raise LLMError("Gemini returned an empty email draft.")
    return EmailDraft(subject=subject, body=body)


def draft_followup(title: str, summary: str, tasks: list[dict]) -> EmailDraft:
    if not settings.gemini_api_key:
        raise LLMError("GEMINI_API_KEY is not set in backend/.env")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    prompt = (
        f"MEETING TITLE: {title}\n\n"
        f"SUMMARY: {summary or 'No summary available.'}\n\n"
        "ACTION ITEMS:\n" + "\n".join(_task_line(t) for t in tasks)
    )

    models = [settings.gemini_model]
    if settings.gemini_fallback_model and settings.gemini_fallback_model != settings.gemini_model:
        models.append(settings.gemini_fallback_model)

    transient_markers = ("503", "429", "500", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "DEADLINE")
    last_error: Exception | None = None

    for model_name in models:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        response_mime_type="application/json",
                        response_schema=EmailDraft,
                        temperature=0.3,
                    ),
                )
                return _clean(EmailDraft.model_validate_json(response.text))
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if not any(m in str(exc) for m in transient_markers):
                    break
                if attempt < 2:
                    time.sleep(3 * (attempt + 1))

    raise LLMError(f"Gemini request failed (tried: {', '.join(models)}): {last_error}")