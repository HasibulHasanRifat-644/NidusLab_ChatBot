"""Question -> retrieved chunks -> LLM (wording only) -> Python arithmetic -> answer + sources.

Design rules (explain these in README):
- The LLM sees only the retrieved chunks and must answer from them alone.
- The LLM never does arithmetic: it picks a calculator and its inputs; Python computes.
- Sources are built in Python from chunk metadata (section, page, type, label),
    so a page number or label can never be invented by the LLM.
- Two refusal gates: a very low retrieval score refuses without calling the LLM;
    otherwise the LLM decides whether the context contains the answer ("found").
"""
import json
import logging
import os
import re
import time
from pathlib import Path

from app import calculators
from app.llm import LLMError

log = logging.getLogger("answer")

NOT_FOUND = "The book does not cover this, so I can't answer it from the book."
# Below this best-match score the question is clearly off-topic; refuse without the LLM.
# Chosen from the retrieval check: in-book questions scored >= 0.67, the clearly
# off-topic one 0.44. It only catches obvious cases; the LLM's "found" decision does
# the real work (N1-N4 scored 0.63-0.71, inside the in-book range). Say this in TEST_REPORT.
MIN_SCORE = 0.50

SYSTEM_PROMPT = f"""You answer questions about one textbook, "Machine Learning Essentials", \
using ONLY the numbered context passages you are given.

Rules:
1. Use only facts stated in the context. Never use outside knowledge. If the context does not \
contain the answer—nor a model, formula, or worked example from which it can be calculated—set \
"found" to false. If the context gives a model, formula, or worked example and the question \
supplies new numbers (including an exercise question), set "found" to true and use a calculator.
2. If the question assumes something the context contradicts (for example, asking "why" or "how" something happens when the context states it does not), set "found" to true, start the answer with "No", and state what the book actually says.
3. NEVER do arithmetic yourself and never write a number you had to compute. Whenever a question \
asks for a calculated value for given numbers (even if the context quotes rounded numbers for the \
same example), choose ONE calculator below and give its inputs from the question and context. \
Write the placeholder {{RESULT}} where the computed result belongs, do not repeat the units after \
{{RESULT}}, and name the book's model or formula you used.
4. Figures are given as text descriptions; use them like any other passage.
5. Put in "used_chunks" the ids (like "c0012") of the passages your answer relies on.
6. Keep the answer short, direct, and in plain text (avoid raw LaTeX commands like \\hat{{y}}; \
write y-hat instead).

Calculators:
{calculators.CALCULATOR_GUIDE}

Reply with ONE JSON object and nothing else:
{{"found": true or false, "answer": "...", "used_chunks": ["c0012"], \
"calculation": null or {{"name": "<calculator>", "args": {{...}}}}}}"""


def build_context(results):
    return "\n\n".join(f"[{c['id']}] {c['text']}" for c, _ in results)


def parse_json(text):
    """Take the first {...} object in the reply (models sometimes add code fences)."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON object in reply")
    data = json.loads(text[start:end + 1])
    if not isinstance(data, dict) or "found" not in data:
        raise ValueError("JSON object lacks 'found'")
    return data


def make_sources(chunk_ids, results):
    by_id = {c["id"]: c for c, _ in results}
    sources, seen = [], set()
    for cid in chunk_ids:
        c = by_id.get(cid)
        if not c:
            continue                                  # id not in the context: ignore it
        key = (c["section"], c["page"], c["type"], c["label"])
        if key not in seen:
            seen.add(key)
            sources.append({"section": c["section"], "page": c["page"],
                            "type": c["type"], "label": c["label"]})
    return sources


FIGURE_PAGES_DIR = Path(__file__).resolve().parent / "static" / "figure_pages"


def _env_rate(name):
    try:
        return max(0.0, float(os.getenv(name, "0") or 0))
    except ValueError:
        return 0.0


def _strip_chunk_header(text):
    if text.startswith("[") and "\n" in text:
        return text.split("\n", 1)[1].strip()
    return text.strip()


def make_visuals(chunk_ids, results):
    by_id = {c["id"]: c for c, _ in results}
    visuals, seen = [], set()
    for cid in chunk_ids:
        c = by_id.get(cid)
        if not c or c["type"] not in ("table", "figure", "formula"):
            continue
        key = (c["section"], c["page"], c["type"], c["label"])
        if key in seen:
            continue
        seen.add(key)
        image_url = None
        if c["type"] == "figure":
            fname = f"page_{c['page']:02d}.png"
            if (FIGURE_PAGES_DIR / fname).is_file():
                image_url = f"/static/figure_pages/{fname}"
        visuals.append({
            "section": c["section"],
            "page": c["page"],
            "type": c["type"],
            "label": c["label"],
            "content": _strip_chunk_header(c["text"]),
            "image_url": image_url,
        })
    return visuals


def _build_metrics(t0, retrieval_ms, llm_ms, usage, llm):
    in_rate = _env_rate("LLM_INPUT_COST_PER_1M")
    out_rate = _env_rate("LLM_OUTPUT_COST_PER_1M")
    cost = (usage["prompt_tokens"] * in_rate + usage["completion_tokens"] * out_rate) / 1_000_000
    return {
        "retrieval_ms": round(retrieval_ms, 1),
        "llm_ms": round(llm_ms, 1),
        "total_ms": round((time.perf_counter() - t0) * 1000, 1),
        "prompt_tokens": usage["prompt_tokens"],
        "completion_tokens": usage["completion_tokens"],
        "total_tokens": usage["total_tokens"],
        "estimated_cost_usd": round(cost, 6),
        "model": str(getattr(llm, "model", "") or ""),
    }


def answer_question(question, retriever, llm, include_details=False):
    t0 = time.perf_counter()
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    def _add_usage():
        u = getattr(llm, "last_usage", None)
        if isinstance(u, dict):
            for k in usage:
                usage[k] += int(u.get(k, 0) or 0)

    def _pack(ans, srcs, visuals, retrieval_ms, llm_ms):
        out = {"answer": ans, "sources": srcs}
        if include_details:
            out["visuals"] = visuals
            out["metrics"] = _build_metrics(t0, retrieval_ms, llm_ms, usage, llm)
        return out

    t_ret = time.perf_counter()
    results = retriever.search(question)
    forced = retriever.label_matches(question)
    retrieval_ms = (time.perf_counter() - t_ret) * 1000

    best = max((s for c, s in results if c not in forced), default=0.0)
    if not results or (best < MIN_SCORE and not forced):
        return _pack(NOT_FOUND, [], [], retrieval_ms, 0.0)

    user = f"Context:\n{build_context(results)}\n\nQuestion: {question}"
    t_llm = time.perf_counter()
    reply = llm.chat(SYSTEM_PROMPT, user)
    _add_usage()
    try:
        data = parse_json(reply)
    except (ValueError, json.JSONDecodeError):
        reply = llm.chat(SYSTEM_PROMPT, user + "\n\nYour previous reply was not valid JSON. "
                                               "Reply with only the JSON object.")
        _add_usage()
        try:
            data = parse_json(reply)
        except (ValueError, json.JSONDecodeError) as exc:
            raise LLMError(f"LLM returned an unusable answer: {exc}")
    llm_ms = (time.perf_counter() - t_llm) * 1000

    if not data.get("found"):
        return _pack(NOT_FOUND, [], [], retrieval_ms, llm_ms)

    answer = str(data.get("answer") or "").strip()
    calc = data.get("calculation")
    if isinstance(calc, dict) and calc.get("name"):
        try:
            result = calculators.run(calc["name"], calc.get("args") or {})
            working = f"{result['working']} (calculated in Python)"
            answer = answer.replace("{RESULT}", working) if "{RESULT}" in answer \
                else f"{answer}\n\nCalculation: {working}"
        except calculators.CalculationError as exc:
            answer = answer.replace("{RESULT}", "[not computed]") + \
                f"\n\n(The calculation could not be completed: {exc}.)"
    answer = answer.replace("{RESULT}", "[not computed]")

    used = [str(x) for x in (data.get("used_chunks") or [])]
    sources = make_sources(used, results)
    cited_ids = used
    if not sources:                                    # model forgot to cite: fall back to best match
        log.warning("LLM cited no valid chunk for %r; using the top retrieved chunk", question)
        cited_ids = [results[0][0]["id"]]
        sources = make_sources(cited_ids, results)
    visuals = make_visuals(cited_ids, results) if include_details else []
    return _pack(answer, sources, visuals, retrieval_ms, llm_ms)