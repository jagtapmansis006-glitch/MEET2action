from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


def _check_date(v):
    if v is None or v == "":
        return None
    if not isinstance(v, str):
        raise ValueError("deadline must be a YYYY-MM-DD string")
    date.fromisoformat(v)
    return v


def _blank_to_none(v):
    if isinstance(v, str) and not v.strip():
        return None
    return v


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    description: str | None = None
    owner: str | None = None
    deadline: str | None = None
    priority: Literal["low", "medium", "high"] = "medium"
    needs_clarification: bool = False

    _v_deadline = field_validator("deadline", mode="before")(_check_date)
    _v_blank = field_validator("owner", "description", mode="before")(_blank_to_none)


class ConfirmRequest(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    transcript_text: str | None = None
    summary: str | None = None
    tasks: list[TaskIn] = Field(min_length=1)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    description: str | None = None
    owner: str | None = None
    deadline: str | None = None
    priority: Literal["low", "medium", "high"] | None = None
    status: Literal["todo", "in_progress", "done"] | None = None

    _v_deadline = field_validator("deadline", mode="before")(_check_date)
    _v_blank = field_validator("owner", "description", mode="before")(_blank_to_none)