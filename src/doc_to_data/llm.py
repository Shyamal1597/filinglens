"""The LLM step. Uses a free local model through Ollama (runs on your GPU).
Swapping in Claude or AWS Bedrock later only changes this file."""
from langchain_ollama import ChatOllama

from .schema import DividendAnnouncement

PROMPT = """You extract dividend information from Indian stock-exchange announcements.

Rules:
- Use only information stated in the document. Never guess.
- source_quote must be copied word for word from the document.
- If you are unsure about any field, set confidence to "low".

Document:
---
{text}
---"""

MAX_CHARS = 12_000  # keep the prompt within a small model's context window


def make_ollama_extractor(model: str = "qwen2.5:7b"):
    llm = ChatOllama(model=model, temperature=0).with_structured_output(DividendAnnouncement)

    def extract(text: str) -> DividendAnnouncement:
        return llm.invoke(PROMPT.format(text=text[:MAX_CHARS]))

    return extract
