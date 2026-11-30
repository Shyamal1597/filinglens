"""Step 1 of the pipeline: get text out of a document."""
from pathlib import Path

from pypdf import PdfReader

MIN_TEXT_CHARS = 50  # below this we assume a scanned PDF with no text layer


def document_to_text(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".txt":  # handy for tests and quick experiments
        return p.read_text(encoding="utf-8")
    reader = PdfReader(p)
    return "\n".join(page.extract_text() or "" for page in reader.pages)
