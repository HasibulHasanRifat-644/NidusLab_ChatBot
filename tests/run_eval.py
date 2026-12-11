"""Run all test questions through the real pipeline (retriever + LLM) and grade what can be graded.

Run from the repo root (needs .env with your LLM settings):
    python tests/run_eval.py

Writes tests/eval_results.md and tests/eval_results.json.
Automatic checks:
  * citation: an expected page (and label, if any) is among the returned sources
  * refusal:  not-in-book questions return sources == []
  * contains: for questions with "must_contain", every listed word/number is in the answer
Everything else is marked "check by hand": read those answers against expected_answer
and record your judgement in TEST_REPORT.md. Do not tune prompts on these questions
without saying so in the report.
"""
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.answer import answer_question  # noqa: E402
from app.llm import LLMClient, LLMError  # noqa: E402
from app.retrieve import Retriever  # noqa: E402

PAUSE_S = 2          # be gentle with free-tier rate limits


def grade(q, out):
    pages = [s["page"] for s in out["sources"]]
    labels = [s["label"] for s in out["sources"]]
    if q["category"] == "not_in_book":
        return {"refused": out["sources"] == [], "citation": None, "contains": None}
    cit = any(p in q["expected_pages"] for p in pages) and \
        (not q["expected_label"] or q["expected_label"] in labels)
    contains = None
    if q.get("must_contain"):
        text = out["answer"].lower()
        contains = all(w.lower() in text for w in q["must_contain"])
    return {"refused": out["sources"] == [], "citation": cit, "contains": contains}


def main():
    questions = json.loads(Path("tests/questions.json").read_text(encoding="utf-8"))
    retriever, llm = Retriever(), LLMClient()
    rows, summary = [], defaultdict(lambda: defaultdict(int))
    failures_in_a_row = 0
    for i, q in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] {q['id']} ...", flush=True)
        try:
            out = answer_question(q["question"], retriever, llm)
            failures_in_a_row = 0
        except LLMError as exc:
            out = {"answer": f"ERROR: {exc}", "sources": []}
            failures_in_a_row += 1
            print(f"    {exc}")
            if failures_in_a_row >= 3:
                sys.exit("Stopped: 3 LLM failures in a row. Run 'python check_llm.py' to find out why.")
        g = grade(q, out)
        rows.append({**q, "got": out, "grade": g})
        s = summary[q["category"]]
        s["n"] += 1
        if q["category"] == "not_in_book":
            s["refused"] += g["refused"]
        else:
            s["citation"] += bool(g["citation"])
            s["wrongly_refused"] += g["refused"]
            if g["contains"] is not None:
                s["auto_checked"] += 1
                s["contains"] += g["contains"]
        time.sleep(PAUSE_S)

    Path("tests/eval_results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    md = ["# Evaluation results\n", "\n## Summary\n",
          "| Category | n | Correct citation | Wrongly refused | Auto answer check | Refused (not-in-book) |",
          "| --- | --- | --- | --- | --- | --- |"]
    for cat, s in summary.items():
        if cat == "not_in_book":
            md.append(f"| {cat} | {s['n']} | - | - | - | {s['refused']}/{s['n']} |")
        else:
            auto = f"{s['contains']}/{s['auto_checked']}" if s["auto_checked"] else "check by hand"
            md.append(f"| {cat} | {s['n']} | {s['citation']}/{s['n']} | {s['wrongly_refused']} | {auto} | - |")
    md.append("\n## Answers (compare each with the expected answer)\n")
    for r in rows:
        src = "; ".join(f"{s['section']}, p.{s['page']}, {s['type']}{', ' + s['label'] if s['label'] else ''}"
                        for s in r["got"]["sources"]) or "(none)"
        md.append("\n\n".join([f"\n### {r['id']} ({r['category']})", f"**Q:** {r['question']}",
                               f"**Expected:** {r['expected_answer']}", f"**Got:** {r['got']['answer']}",
                               f"**Sources:** {src}", f"**Auto checks:** {r['grade']}"]))
    Path("tests/eval_results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[2:4 + len(summary)]))
    print("\nFull results: tests/eval_results.md")


if __name__ == "__main__":
    main()
