import re
import time
from datetime import date

from app.config import settings
from app.schemas.meeting import ExtractedTask, MeetingExtraction


class LLMError(Exception):
    pass


SYSTEM_PROMPT = """You are an assistant that turns meeting transcripts into structured action items.

STRICT RULES:
1. Only use information that is explicitly in the transcript.
2. NEVER invent names. If no person is clearly assigned to a task, set owner to null.
3. NEVER invent deadlines. Only set a deadline if the transcript states a date, or a relative
   date that can be resolved exactly from TODAY (for example "tomorrow" or "this Friday").
   Vague phrases such as "soon", "next month", "ASAP" or "later" must give deadline = null.
4. Deadlines must be formatted as YYYY-MM-DD, or null.
5. If the owner or deadline is missing, vague or ambiguous, set needs_clarification = true and
   explain briefly in clarification_note.
6. priority must be one of: low, medium, high. Use high only if urgency is stated in the transcript.
7. Only include real action items (something someone needs to do). Do not include discussion points.
8. summary: 3-5 sentences covering the key decisions and topics of the meeting.
"""


def _sanitize(data: MeetingExtraction, transcript: str) -> MeetingExtraction:
    """Guardrails applied AFTER the LLM answers, so we never trust it blindly."""
    transcript_lower = transcript.lower()
    cleaned: list[ExtractedTask] = []

    for task in data.tasks:
        note_parts = [task.clarification_note] if task.clarification_note else []
        flag = task.needs_clarification

        # Owner must actually appear in the transcript (anti-hallucination).
        if task.owner:
            tokens = [t for t in re.split(r"\s+", task.owner.strip()) if len(t) >= 2]
            found = any(
                re.search(rf"\b{re.escape(t.lower())}\b", transcript_lower) for t in tokens
            )
            if not found:
                task.owner = None
                flag = True
                note_parts.append("Owner was not found in the transcript and was removed.")

        # Deadline must be a real date.
        if task.deadline:
            try:
                date.fromisoformat(task.deadline)
            except ValueError:
                task.deadline = None
                flag = True
                note_parts.append("Deadline was not a valid date and was removed.")

        if not task.owner and not any("owner" in n.lower() for n in note_parts):
            flag = True
            note_parts.append("No owner assigned.")

        if task.priority not in ("low", "medium", "high"):
            task.priority = "medium"

        task.needs_clarification = flag
        task.clarification_note = " ".join(note_parts) if note_parts else None
        cleaned.append(task)

    data.tasks = cleaned
    return data


def extract_meeting(transcript: str) -> MeetingExtraction:
    if not settings.gemini_api_key:
        raise LLMError("GEMINI_API_KEY is not set in backend/.env")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    today = date.today()
    prompt = (
        f"TODAY is {today.isoformat()} ({today.strftime('%A')}).\n\n"
        f'MEETING TRANSCRIPT:\n"""\n{transcript}\n"""'
    )

    # Try the main model first, then the fallback model if one is configured.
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
                        response_schema=MeetingExtraction,
                        temperature=0.2,
                    ),
                )
                data = MeetingExtraction.model_validate_json(response.text)
                return _sanitize(data, transcript)
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if not any(m in str(exc) for m in transient_markers):
                    break  # not a temporary problem: skip to the next model
                if attempt < 2:
                    time.sleep(3 * (attempt + 1))  # wait 3s, then 6s

    raise LLMError(f"Gemini request failed (tried: {', '.join(models)}): {last_error}")