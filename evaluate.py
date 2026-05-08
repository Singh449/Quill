"""
Run RAGAS evaluation on a sample question set.

Usage:
    python evaluate.py --pdf path/to/doc.pdf --questions questions.txt

questions.txt — one question per line (optionally tab-separated ground truth answers).
"""

import argparse
import json
from pathlib import Path

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_recall, context_precision

from rag import PDFChatEngine


def load_questions(path: str) -> tuple[list[str], list[str | None]]:
    questions, ground_truths = [], []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        parts = line.split("\t", 1)
        questions.append(parts[0].strip())
        ground_truths.append(parts[1].strip() if len(parts) > 1 else None)
    return questions, ground_truths


def build_dataset(engine: PDFChatEngine, questions: list[str], ground_truths: list[str | None]) -> Dataset:
    rows = []
    for q, gt in zip(questions, ground_truths):
        answer, sources = engine.ask(q)
        contexts = [s["snippet"] for s in sources]
        row = {"question": q, "answer": answer, "contexts": contexts}
        if gt:
            row["ground_truth"] = gt
        rows.append(row)
    return Dataset.from_list(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--questions", required=True)
    parser.add_argument("--out", default="ragas_results.json")
    args = parser.parse_args()

    engine = PDFChatEngine()
    print(f"Ingesting {args.pdf}…")
    n = engine.ingest(args.pdf)
    print(f"Indexed {n} chunks.")

    questions, ground_truths = load_questions(args.questions)
    print(f"Running {len(questions)} questions…")
    dataset = build_dataset(engine, questions, ground_truths)

    has_ground_truth = any(gt is not None for gt in ground_truths)
    metrics = [faithfulness, answer_relevancy]
    if has_ground_truth:
        metrics += [context_recall, context_precision]

    result = evaluate(dataset, metrics=metrics)
    scores = result.to_pandas().mean(numeric_only=True).to_dict()

    print("\n=== RAGAS Scores ===")
    for k, v in scores.items():
        print(f"  {k}: {v:.3f}")

    Path(args.out).write_text(json.dumps(scores, indent=2))
    print(f"\nSaved to {args.out}")


if __name__ == "__main__":
    main()
