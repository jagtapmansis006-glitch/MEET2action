from pydantic import BaseModel


class ExtractedTask(BaseModel):
    title: str
    description: str | None
    owner: str | None          # null = nobody was named in the transcript
    deadline: str | None       # YYYY-MM-DD, or null if missing/ambiguous
    priority: str              # low | medium | high
    needs_clarification: bool
    clarification_note: str | None


class MeetingExtraction(BaseModel):
    summary: str
    tasks: list[ExtractedTask]