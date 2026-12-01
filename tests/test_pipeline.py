from datetime import date
from pathlib import Path

from doc_to_data.graph import build_graph
from doc_to_data.schema import DividendAnnouncement

SAMPLE = str(Path(__file__).parent / "fixtures" / "sample_announcement.txt")
GOOD_QUOTE = "has declared an interim dividend of Rs. 5.50 per equity share"


def fake_extractor(**overrides):
    """Stands in for the LLM so tests are fast, free and deterministic."""
    fields = dict(company_name="Example Industries Limited", dividend_type="interim",
                  dividend_per_share=5.5, record_date=date(2026, 12, 4),
                  source_quote=GOOD_QUOTE, confidence="high")
    fields.update(overrides)
    return lambda text: DividendAnnouncement(**fields)


def test_good_extraction_is_accepted():
    state = build_graph(fake_extractor()).invoke({"path": SAMPLE})
    assert state["status"] == "accepted", state["issues"]


def test_hallucinated_quote_goes_to_exception_queue():
    state = build_graph(fake_extractor(source_quote="declared a final dividend of Rs. 9 per share")).invoke({"path": SAMPLE})
    assert state["status"] == "exception"
    assert any("not found in document" in i for i in state["issues"])


def test_amount_not_in_quote_is_flagged():
    state = build_graph(fake_extractor(dividend_per_share=7.0)).invoke({"path": SAMPLE})
    assert state["status"] == "exception"


def test_low_confidence_goes_to_exception_queue():
    state = build_graph(fake_extractor(confidence="low")).invoke({"path": SAMPLE})
    assert state["status"] == "exception"


def test_llm_failure_goes_to_exception_queue():
    def broken(text):
        raise ValueError("model returned invalid JSON")
    state = build_graph(broken).invoke({"path": SAMPLE})
    assert state["status"] == "exception"
    assert any("extraction failed" in i for i in state["issues"])


def test_empty_document_goes_to_exception_queue(tmp_path):
    empty = tmp_path / "scan.txt"
    empty.write_text("   ")
    state = build_graph(fake_extractor()).invoke({"path": str(empty)})
    assert state["status"] == "exception"
    assert any("OCR" in i for i in state["issues"])


# --- Rule 1b-0: record-date sanity ---

def test_future_record_date_goes_to_exception_queue():
    """A date like 4422-04-04 is obviously wrong — the LLM hallucinated it."""
    state = build_graph(fake_extractor(record_date=date(4422, 4, 4))).invoke({"path": SAMPLE})
    assert state["status"] == "exception"
    assert any("record_date" in i for i in state["issues"])


def test_ancient_record_date_goes_to_exception_queue():
    """1882 is not a valid record date for a 2026 filing."""
    state = build_graph(fake_extractor(record_date=date(1882, 2, 18))).invoke({"path": SAMPLE})
    assert state["status"] == "exception"
    assert any("record_date" in i for i in state["issues"])


# --- Rule 1b-0: dividend type grounding ---

def test_wrong_dividend_type_goes_to_exception_queue():
    """Document says 'interim' but LLM returned 'final' — must be caught."""
    state = build_graph(fake_extractor(dividend_type="final")).invoke({"path": SAMPLE})
    assert state["status"] == "exception"
    assert any("dividend_type" in i for i in state["issues"])


# --- Rule 1b-0: company name grounding ---

def test_wrong_company_name_goes_to_exception_queue():
    """LLM returned a company name that doesn't appear in the document."""
    state = build_graph(fake_extractor(company_name="Totally Fake Corp")).invoke({"path": SAMPLE})
    assert state["status"] == "exception"
    assert any("company_name" in i for i in state["issues"])


def test_company_name_allows_ltd_vs_limited():
    """'Example Industries Ltd' should match 'Example Industries Limited' in the doc."""
    state = build_graph(fake_extractor(company_name="Example Industries Ltd")).invoke({"path": SAMPLE})
    assert state["status"] == "accepted", state["issues"]
