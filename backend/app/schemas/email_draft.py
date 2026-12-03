import re

from pydantic import BaseModel, Field, field_validator

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class EmailDraft(BaseModel):
    subject: str
    body: str


class SendEmailRequest(BaseModel):
    to: list[str] = Field(min_length=1, max_length=10)
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=10000)

    @field_validator("to")
    @classmethod
    def check_addresses(cls, value: list[str]) -> list[str]:
        cleaned = [addr.strip() for addr in value]
        for addr in cleaned:
            if not EMAIL_RE.match(addr):
                raise ValueError("Invalid email address: " + addr)
        return cleaned

    @field_validator("subject")
    @classmethod
    def check_subject(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Subject cannot be empty.")
        if "\n" in value or "\r" in value:
            raise ValueError("Subject must be a single line.")
        return value