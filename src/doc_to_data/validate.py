"""Business rules the LLM's answer must pass. Anything that fails goes to
the exception queue for a human, instead of being silently accepted."""
import re
from datetime import date, timedelta

from .schema import DividendAnnouncement

MAX_PLAUSIBLE_DPS = 1000.0  # rupees per share; above this, a human should look
DATE_WINDOW_YEARS = 2  # record date must be within ±2 years of today


def _normalise(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def find_issues(result: DividendAnnouncement, document_text: str) -> list[str]:
    issues: list[str] = []
    doc_norm = _normalise(document_text)
    if _normalise(result.source_quote) not in doc_norm:
        issues.append("source_quote not found in document (possible hallucination)")
    amount = f"{result.dividend_per_share:g}"
    if amount not in result.source_quote:
        issues.append(f"dividend_per_share {amount} does not appear in source_quote")
    if result.dividend_per_share > MAX_PLAUSIBLE_DPS:
        issues.append(f"dividend_per_share {amount} is implausibly high")
    if result.confidence == "low":
        issues.append("model reported low confidence")
    company_norm = _normalise(result.company_name)
    company_norm_alt = company_norm.replace(" limited", " ltd").replace(" ltd", " limited")
    if company_norm not in doc_norm and company_norm_alt not in doc_norm:
        issues.append(
            f"company_name '{result.company_name}' not found in document text"
        )
    if result.dividend_type.lower() not in doc_norm:
        issues.append(
            f"dividend_type '{result.dividend_type}' not found in document text"
        )
    if result.record_date is not None:
        today = date.today()
        lower = today - timedelta(days=365 * DATE_WINDOW_YEARS)
        upper = today + timedelta(days=365 * DATE_WINDOW_YEARS)
        if not (lower <= result.record_date <= upper):
            issues.append(
                f"record_date {result.record_date} is outside ±{DATE_WINDOW_YEARS} year window"
            )
    return issues
