"""Retrieval-only check, BEFORE any LLM: is the right page in the top results?

Run from the repo root (after build_index.py):
    python tests/retrieval_check.py

For every in-book question it reports HIT if any retrieved chunk's page is in
expected_pages (and, when a label is expected, whether that label was retrieved).
For not-in-book questions it prints the best score, which is what a refusal
threshold would look at. Fix retrieval misses before writing the answer step:
an LLM cannot answer from chunks it never saw.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.retrieve import TOP_K, Retriever  # noqa: E402

QUESTIONS = Path("tests/questions.json")


def run(retriever, questions, k=TOP_K):
    per_cat = defaultdict(lambda: [0, 0])
    lines = []
    for q in questions:
        results = retriever.search(q["question"], k=k)
        pages = [c["page"] for c, _ in results]
        labels = [c["label"] for c, _ in results if c["label"]]
        best = results[0][1] if results else 0.0
        if not q["expected_pages"]:
            lines.append(f"  {q['id']:<4} not-in-book  best score {best:.3f}  pages {pages}")
            continue
        hit = any(p in q["expected_pages"] for p in pages)
        label_ok = (not q["expected_label"]) or q["expected_label"] in labels
        per_cat[q["category"]][0] += int(hit and label_ok)
        per_cat[q["category"]][1] += 1
        status = "HIT " if hit and label_ok else "MISS"
        note = "" if label_ok else f"  (label {q['expected_label']} not retrieved)"
        lines.append(f"{status} {q['id']:<4} want p.{q['expected_pages']}  got {pages}  best {best:.3f}{note}")
    return per_cat, lines


def main():
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    per_cat, lines = run(Retriever(), questions)
    print("\n".join(lines))
    print("\nTop-{} retrieval by category:".format(TOP_K))
    total_hit = total = 0
    for cat, (hit, n) in per_cat.items():
        print(f"  {cat:<14} {hit}/{n}")
        total_hit, total = total_hit + hit, total + n
    print(f"  {'ALL':<14} {total_hit}/{total}")


if __name__ == "__main__":
    main()
