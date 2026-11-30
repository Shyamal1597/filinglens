"""Run the pipeline over a folder of documents.

    python -m doc_to_data.cli data/pdfs
"""
import json
import sys
from pathlib import Path

from .graph import build_graph
from .llm import make_ollama_extractor


def main(folder: str, model: str = "qwen2.5:7b") -> None:
    graph = build_graph(make_ollama_extractor(model))
    out = Path("results")
    out.mkdir(exist_ok=True)
    counts = {"accepted": 0, "exception": 0}
    with open(out / "accepted.jsonl", "w", encoding="utf-8") as ok, \
         open(out / "exceptions.jsonl", "w", encoding="utf-8") as bad:
        for path in sorted(Path(folder).glob("*.pdf")):
            state = graph.invoke({"path": str(path)})
            row = {"file": path.name, "issues": state.get("issues", [])}
            if "extraction" in state:
                row["data"] = state["extraction"].model_dump(mode="json")
            (ok if state["status"] == "accepted" else bad).write(json.dumps(row) + "\n")
            counts[state["status"]] += 1
            print(f"{state['status']:>9}  {path.name}  {row['issues'] or ''}")
    print(f"\n{counts['accepted']} accepted, {counts['exception']} sent to exception queue")


if __name__ == "__main__":
    main(*sys.argv[1:])
