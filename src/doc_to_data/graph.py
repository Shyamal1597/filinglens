"""The LangGraph workflow:

    load_text ──(no text?)──────────────────────────► exception
        │
        ▼
    extract (LLM) ──(LLM error?)────────────────────► exception
        │
        ▼
    validate ──(rule broken?)───────────────────────► exception
        │
        ▼
    accept

State is a plain dict that each node reads from and adds to.
"""
from typing import Callable, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from .schema import DividendAnnouncement
from .text import MIN_TEXT_CHARS, document_to_text
from .validate import find_issues

Extractor = Callable[[str], DividendAnnouncement]


class PipelineState(TypedDict, total=False):
    path: str
    text: str
    extraction: DividendAnnouncement
    issues: list[str]
    status: Literal["accepted", "exception"]


def build_graph(extractor: Extractor):
    def load_text(state: PipelineState) -> PipelineState:
        text = document_to_text(state["path"])
        if len(text.strip()) < MIN_TEXT_CHARS:
            return {"text": text, "issues": ["no text layer in document (needs OCR)"]}
        return {"text": text, "issues": []}

    def extract(state: PipelineState) -> PipelineState:
        try:
            return {"extraction": extractor(state["text"])}
        except Exception as exc:  # malformed JSON, model down, schema violation...
            return {"issues": [f"extraction failed: {type(exc).__name__}: {exc}"]}

    def validate(state: PipelineState) -> PipelineState:
        return {"issues": find_issues(state["extraction"], state["text"])}

    def accept(state: PipelineState) -> PipelineState:
        return {"status": "accepted"}

    def exception(state: PipelineState) -> PipelineState:
        return {"status": "exception"}

    def ok_or_exception(next_node: str):
        def route(state: PipelineState) -> str:
            return "exception" if state.get("issues") else next_node
        return route

    g = StateGraph(PipelineState)
    for name, fn in [("load_text", load_text), ("extract", extract), ("validate", validate),
                     ("accept", accept), ("exception", exception)]:
        g.add_node(name, fn)
    g.add_edge(START, "load_text")
    g.add_conditional_edges("load_text", ok_or_exception("extract"), ["extract", "exception"])
    g.add_conditional_edges("extract", ok_or_exception("validate"), ["validate", "exception"])
    g.add_conditional_edges("validate", ok_or_exception("accept"), ["accept", "exception"])
    g.add_edge("accept", END)
    g.add_edge("exception", END)
    return g.compile()
