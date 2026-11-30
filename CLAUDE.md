# doc-to-data: working conventions for AI coding sessions

## What this project is
An LLM pipeline that turns documents into validated, structured data. Anything that can't be verified goes to an exception queue for human review. First use case: public BSE dividend announcements. Read `README.md` for the architecture and status checklist.

## Layout
- `src/doc_to_data/schema.py`: Pydantic output schema (what the LLM must return)
- `src/doc_to_data/text.py`: document → text (PDF via pypdf; `.txt` for tests)
- `src/doc_to_data/llm.py`: the only file that knows which model is used (Ollama locally; Bedrock later)
- `src/doc_to_data/validate.py`: business rules and the grounding check
- `src/doc_to_data/graph.py`: LangGraph workflow (load_text → extract → validate → accept / exception)
- `src/doc_to_data/cli.py`: run over a folder, write `results/accepted.jsonl` and `results/exceptions.jsonl`
- `tests/`: pytest, using a fake extractor (no model calls)

## Rules
1. **Public data only.** Documents come from public exchange websites. Never commit PDFs (they're gitignored) or any private or employer data.
2. **Tests first for every new rule or node.** `pytest -q` must pass before any commit. Tests never call a real model; use a fake extractor.
3. **Model-specific code stays in `llm.py`.** The graph, schema and rules must not import a provider SDK.
4. **Never weaken the grounding check** (quote must appear in the document; amount must appear in the quote) to make results look better. Fix the prompt, the schema or the data instead, and record why.
5. **The owner must be able to explain every line.** Prefer small, plain code over clever abstractions. When adding something new, explain it briefly in the session and in a comment if the reason isn't obvious.
6. **Secrets** (API keys, AWS credentials) go in `.env` (gitignored) or the environment, never in code.
7. Update the README status checklist when a step is done.
