"""Business rules the LLM's answer must pass. Anything that fails goes to
the exception queue for a human, instead of being silently accepted."""
import re

from .schema import DividendAnnouncement

MAX_PLAUSIBLE_DPS = 1000.0  # rupees per share; above this, a human should look


def _normalise(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def find_issues(result: DividendAnnouncement, document_text: str) -> list[str]:
    issues: list[str] = []
    # Grounding check: the quote must really exist in the document.
    # This is the main defence against hallucinated values.
    if _normalise(result.source_quote) not in _normalise(document_text):
        issues.append("source_quote not found in document (possible hallucination)")
    # The amount the model returned should appear inside its own quote.
    amount = f"{result.dividend_per_share:g}"
    if amount not in result.source_quote:
        issues.append(f"dividend_per_share {amount} does not appear in source_quote")
    if result.dividend_per_share > MAX_PLAUSIBLE_DPS:
        issues.append(f"dividend_per_share {amount} is implausibly high")
    if result.confidence == "low":
        issues.append("model reported low confidence")
    return issues
