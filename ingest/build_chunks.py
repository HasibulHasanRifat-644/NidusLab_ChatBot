"""Step 2: turn the book + your hand-checked files into chunks.

Run from the repo root (after extract_dump.py and after you have written the curated files):
    python ingest/build_chunks.py

Inputs:
    data/Machine_Learning_Essentials.pdf   body text (headings, paragraphs, boxed units)
    data/curated/tables.md                  15 tables, hand-fixed       -> type "table"
    data/curated/figures.md                 18 figure descriptions      -> type "figure"
    data/curated/formulas.md                4 numbered equations        -> type "formula"
Output:
    data/chunks.json          list of {id, type, label, section, page, page_end, text}
    debug/chunks_review.md    the same chunks, easy to read: skim it once

Chunking rules (explain these in README):
  * tables, figures, formulas: one chunk each, never split (they come from the curated files)
  * boxed units (definitions, worked examples, other boxes): one chunk each, never split
  * ordinary paragraphs: merged with neighbours in the same section up to ~MAX_WORDS words
  * a new section always starts a new chunk
  * text inside tables and figures is dropped from the body text (it is covered by the curated files)
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pymupdf

PDF = Path("data/Machine_Learning_Essentials.pdf")
CURATED = Path("data/curated")
OUT = Path("data/chunks.json")

MAX_WORDS = 220            # about 300 tokens; most of the book's units are 40-150 words
HEADER_BOTTOM = 40         # running header ("12 CHAPTER 3 ...") sits above this y
FOOTER_TOP = 680           # page number on chapter-opening pages sits below this y
BODY_MIN_SIZE = 9.5        # body text is ~10pt; figure labels and captions are <= 9pt
BOX_INDENT = 6             # boxed units are indented ~9-11pt from the page's left margin
FIRST_BODY_PAGE = 5        # pages 1-4 = title, preface, contents (preface kept separately)

HEADING_RE = re.compile(r"^(\d\.\d|A\.\d)\s+(.+)$")
NUMBER_ONLY_RE = re.compile(r"^(\d\.\d|A\.\d)$")
CHAPTER_RE = re.compile(r"^(\d|A)\s+(.+)$")
CAPTION_RE = re.compile(r"^(Table|Figure) [A-Z0-9]+\.\d+\.\d+\.")
CURATED_HEADER_RE = re.compile(r"^## ((?:Table|Figure|Equation) [A-Z0-9]+\.\d+\.\d+) \(PDF p\.(\d+), (.+)\)\s*$")


def clean(text):
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s+([-–,.;:?)’])", r"\1", text)
    text = re.sub(r"\bm 2\b", "m²", text)          # superscript lost in extraction: "70 m 2" -> "70 m²"
    return text.strip()


def block_info(block):
    spans = [s for line in block.get("lines", []) for s in line["spans"] if s["text"].strip()]
    if not spans:
        return None
    lines = [" ".join(s["text"].strip() for s in line["spans"] if s["text"].strip())
             for line in block["lines"]]
    return {
        "text": clean(" ".join(l for l in lines if l)),
        "lines": [clean(l) for l in lines if l.strip()],
        "size": max(s["size"] for s in spans),
        "fonts": {s["font"] for s in spans},
        "bbox": block["bbox"],
    }


def inside(bbox, region, pad=2):
    x0, y0, x1, y1 = bbox
    return x0 >= region[0] - pad and y0 >= region[1] - pad and x1 <= region[2] + pad and y1 <= region[3] + pad


def page_blocks(page):
    """Body-text blocks of one page, with headers, footers, figure labels, captions and tables removed."""
    has_table_caption = any(CAPTION_RE.match(clean(b["text"])) and b["text"].startswith("Table")
                            for b in filter(None, map(block_info, page.get_text("dict")["blocks"])))
    table_regions = [t.bbox for t in page.find_tables().tables] if has_table_caption else []

    kept = []
    for raw in page.get_text("dict")["blocks"]:
        b = block_info(raw)
        if not b:
            continue
        x0, y0, x1, y1 = b["bbox"]
        if y1 <= HEADER_BOTTOM or y0 >= FOOTER_TOP:
            continue                                   # running header / page number
        if any(f.startswith("DejaVu") for f in b["fonts"]):
            continue                                   # matplotlib figure text
        if CAPTION_RE.match(b["text"]):
            continue                                   # caption: lives in curated files
        if any(inside(b["bbox"], r) for r in table_regions):
            continue                                   # table cells: live in curated tables.md
        is_box_title = b["text"].startswith(("Worked Example", "Definition"))
        if b["size"] < BODY_MIN_SIZE and not is_box_title:
            continue                                   # tikz figure labels etc.
        kept.append(b)
    return kept


def left_margin(blocks):
    xs = [round(b["bbox"][0]) for b in blocks if b["size"] < 12]
    return Counter(xs).most_common(1)[0][0] if xs else 0


def body_chunks(doc):
    chunks, buf = [], None
    section, chapter, chapter_no, chapter_section = "Preface", "", "", ""

    def flush():
        nonlocal buf
        if buf and buf["parts"]:
            chunks.append({"type": "text", "label": "", "section": buf["section"],
                           "page": buf["page"], "page_end": buf["page_end"],
                           "body": " ".join(buf["parts"]), "box": buf["box"]})
        buf = None

    def add(text, page, box):
        nonlocal buf
        words = len(text.split())
        if buf is None or buf["box"] != box or buf["section"] != section or \
                (not box and buf["words"] + words > MAX_WORDS):
            flush()
            buf = {"section": section, "page": page, "page_end": page, "parts": [], "words": 0, "box": box}
        buf["parts"].append(text)
        buf["words"] += words
        buf["page_end"] = page

    # Preface (PDF p.2) as its own section
    for b in page_blocks(doc[1]):
        if b["size"] < 12:
            add(b["text"], 2, False)
    flush()

    box_id = 0
    for pno in range(FIRST_BODY_PAGE - 1, len(doc)):
        blocks = page_blocks(doc[pno])
        margin = left_margin(blocks)
        for i, b in enumerate(blocks):
            text = b["text"]
            if b["size"] >= 20:                           # chapter number and/or chapter title
                flush()
                lines = [l for l in b["lines"] if l]
                if re.fullmatch(r"\d|A", lines[0]):        # "7 Trees, Ensembles ..." or just "1"
                    chapter_no, lines = lines[0], lines[1:]
                    chapter = ""
                if lines:
                    chapter = clean(" ".join(lines))
                name = "Appendix" if chapter_no == "A" else "Chapter"
                section = chapter_section = f"{name} {chapter_no} {chapter}".strip()
                continue
            if text.startswith("Chapter Summary") or (b["size"] > 12 and text.startswith("Exercises")):
                flush()                                   # summaries / exercises: own chunks
                kind = "Chapter Summary" if text.startswith("Chapter Summary") else "Exercises"
                section = f"{chapter_section}, {kind}"
                if kind == "Exercises":
                    continue
                add(text, pno + 1, False)
                continue
            if b["size"] > 12:                            # section heading
                m = HEADING_RE.match(text)
                if m:
                    flush()
                    section = f"{m.group(1)} {m.group(2)}"
                    continue
                if NUMBER_ONLY_RE.match(text) and i + 1 < len(blocks):
                    flush()
                    section = f"{text} {blocks[i + 1]['text']}"
                    blocks[i + 1]["text"] = ""
                    continue
            if not text:
                continue
            if section.endswith("Chapter Summary"):      # summary bullets stay with their title
                add(text, pno + 1, False)
                continue
            boxed = b["bbox"][0] >= margin + BOX_INDENT
            starts_box = text.startswith(("Worked Example", "Definition"))
            if boxed:
                if starts_box or buf is None or not buf["box"]:
                    box_id += 1                           # a new boxed unit begins
                    flush()
                add(text, pno + 1, box_id)
            else:
                add(text, pno + 1, False)
    flush()
    return chunks


def curated_chunks(path, kind):
    if not path.exists():
        print(f"WARNING: {path} not found; no {kind} chunks")
        return []
    out = []
    parts = re.split(r"(?m)^(?=## )", path.read_text(encoding="utf-8"))
    for part in parts:
        lines = part.strip().splitlines()
        if not lines:
            continue
        m = CURATED_HEADER_RE.match(lines[0])
        if not m:
            continue
        label, page, section = m.group(1), int(m.group(2)), m.group(3).strip()
        body_lines = [l for l in lines[1:] if not l.startswith(("Image:", "Verified:"))]
        body = "\n".join(body_lines).strip()
        if kind == "figure":
            if "TODO" in body or "Verified: yes" not in part:
                print(f"WARNING: {label} is not finished or not marked 'Verified: yes'")
        out.append({"type": kind, "label": label if kind != "formula" else "",
                    "equation": label if kind == "formula" else "",
                    "section": section, "page": page, "page_end": page, "body": body})
    return out


def main():
    try:
        doc = pymupdf.open(PDF)
    except Exception as exc:
        sys.exit(f"Could not open PDF '{PDF}': {exc}")

    chunks = body_chunks(doc)
    chunks += curated_chunks(CURATED / "tables.md", "table")
    chunks += curated_chunks(CURATED / "figures.md", "figure")
    chunks += curated_chunks(CURATED / "formulas.md", "formula")

    for i, c in enumerate(chunks):
        c["id"] = f"c{i:04d}"
        tag = c["label"] or c.get("equation") or ""
        header = f"[{c['section']} | PDF p.{c['page']} | {c['type']}{' | ' + tag if tag else ''}]"
        c["text"] = f"{header}\n{c['body']}"
        c.pop("box", None)

    OUT.write_text(json.dumps(chunks, ensure_ascii=False, indent=1), encoding="utf-8")
    Path("debug").mkdir(exist_ok=True)                    # human-readable copy: READ IT
    Path("debug/chunks_review.md").write_text(
        "\n\n".join(f"### {c['id']}  ({len(c['body'].split())} words)\n{c['text']}" for c in chunks),
        encoding="utf-8")

    by_type = Counter(c["type"] for c in chunks)
    words = sorted(len(c["body"].split()) for c in chunks if c["type"] == "text")
    print(f"chunks: {len(chunks)}  by type: {dict(by_type)}")
    if words:
        print(f"text chunk words: min {words[0]}, median {words[len(words) // 2]}, max {words[-1]}")
    print("Expected: table 15, figure 18, formula 4")


if __name__ == "__main__":
    main()
