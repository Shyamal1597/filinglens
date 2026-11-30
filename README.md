# FilingLens

**Grounded data extraction from financial filings** (formerly doc-to-data)

Turn financial filings into **validated, structured data** with an LLM pipeline, and send anything that can't be verified to an **exception queue** for human review instead of guessing.

First use case: public BSE dividend announcements → `company_name`, `dividend_type`, `dividend_per_share`, `record_date`, `source_quote`, `confidence`.

## How it works

```
load_text ──(no text layer?)─────────► exception
    │
extract (LLM, structured output) ─(error?)─► exception
    │
validate (business rules) ─(rule broken?)──► exception
    │
accept
```

- **Structured output:** the LLM must return a Pydantic `DividendAnnouncement`. Malformed answers fail fast.
- **Grounding check:** `source_quote` must appear word for word in the document, and the amount must appear in the quote. This is the main defence against hallucinated values.
- **Human-in-the-loop:** low confidence, failed rules, scanned PDFs and model errors all go to `results/exceptions.jsonl`.
- **Swappable model:** runs on a free local model via Ollama today; Claude or AWS Bedrock is a change to `llm.py` only.

## Status

- [x] 1a. LangGraph pipeline + Pydantic schema + validation rules + tests
- [ ] 1b. Golden set (15–20 hand-labelled documents) + precision / recall / F1 + cost per document
- [ ] 1c. LangSmith tracing
- [ ] 1d. AWS: Textract (OCR for scanned PDFs) + Bedrock + Lambda + S3
- [ ] 1e. Terraform
- [ ] 1f. GitHub Actions (tests + eval gate)

## Run it (Windows, PowerShell)

```powershell
# 1. Install Ollama (https://ollama.com), then pull a model that fits a 16 GB GPU
ollama pull qwen2.5:7b

# 2. Set up Python
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

# 3. Tests (no model needed)
pytest -q

# 4. Put 10-20 public BSE dividend-announcement PDFs in data\pdfs, then:
python -m doc_to_data.cli data\pdfs
```

Data: public corporate announcements from bseindia.com only.
