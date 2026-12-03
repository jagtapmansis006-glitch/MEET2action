import io

from pypdf import PdfReader

MAX_BYTES = 5 * 1024 * 1024      # 5 MB upload limit
MAX_CHARS = 60_000               # keep the LLM prompt a sane size


class TranscriptError(Exception):
    pass


def extract_text(filename: str, data: bytes) -> str:
    if len(data) > MAX_BYTES:
        raise TranscriptError("File is too large (max 5 MB).")

    name = (filename or "").lower()

    if name.endswith(".txt"):
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = data.decode("latin-1")
    elif name.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(data))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        except Exception:
            raise TranscriptError("Could not read this PDF.")
    else:
        raise TranscriptError("Only .txt and .pdf files are supported.")

    text = text.strip()
    if not text:
        raise TranscriptError(
            "No text found in the file. (Scanned PDFs need OCR, which is not supported.)"
        )

    return text[:MAX_CHARS]