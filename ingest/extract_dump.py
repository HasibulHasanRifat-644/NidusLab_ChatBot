"""Step 1 (tonight): dump what PyMuPDF extracts from the book so you can READ it.

Run from the repo root:
    python ingest/extract_dump.py data/Machine_Learning_Essentials.pdf

Writes (all in debug/, which is for your eyes, not for the chatbot):
    debug/pages/page_NN.txt     raw text of every PDF page (1-48)
    debug/sections.csv          every section heading with its PDF page
    debug/inventory.csv         every table/figure caption: label, PDF page, section
    debug/tables_draft.md       first-draft Markdown of each captioned table (HAND-FIX these)
    debug/figures_template.md   one entry per figure (label, page, section, full caption) to fill in
    debug/figure_pages/*.png    PDF pages that hold a figure, rendered at 150 dpi
"""
import csv
import re
import sys
from pathlib import Path

import pymupdf  # pip install pymupdf

HEADING_RE = re.compile(r"^(\d\.\d|A\.\d)\s+(.+)$")   # "3.5 Regularisation"
NUMBER_ONLY_RE = re.compile(r"^(\d\.\d|A\.\d)$")      # "6.1" on its own line
CAPTION_RE = re.compile(r"^(Table|Figure) ([A-Z0-9]+\.\d+\.\d+)\.\s*(.*)$")
HEADING_MIN_SIZE = 12  # body text is ~11pt, section headings are ~14.3pt


def page_lines(page):
    """Yield (text, max_font_size) for each text line on the page, in order."""
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            spans = [s for s in line["spans"] if s["text"].strip()]
            if spans:
                # Spans carry no space between them, so join with " " and then
                # remove the stray space before punctuation ("k -Nearest" -> "k-Nearest").
                text = " ".join(s["text"].strip() for s in spans)
                text = re.sub(r"\s+([-–,.;:?)])", r"\1", re.sub(r"\s+", " ", text))
                yield text, max(s["size"] for s in spans)


def find_sections(doc):
    """Return {"3.5": ("3.5 Regularisation", pdf_page)} for every section heading.

    Pages 1-4 (title, preface, contents) are skipped so the table of contents
    is not mistaken for headings.
    """
    sections = {}
    for pno in range(4, len(doc)):
        lines = list(page_lines(doc[pno]))
        for i, (text, size) in enumerate(lines):
            if size < HEADING_MIN_SIZE:
                continue
            m = HEADING_RE.match(text)
            if m:
                num, title = m.group(1), m.group(2)
            elif NUMBER_ONLY_RE.match(text) and i + 1 < len(lines):
                num, title = text, lines[i + 1][0]   # e.g. "6.1" / "k-Nearest Neighbours"
            else:
                continue
            sections.setdefault(num, (f"{num} {title}", pno + 1))
    return sections


def section_for_label(label, sections):
    """Figure 3.4.1 -> section 3.4. Use the label NUMBER, not where LaTeX put the float."""
    num = ".".join(label.split()[1].split(".")[:2])
    return sections.get(num, (num, None))[0]


def find_captions(doc):
    """Captions start a text block ('Table 3.5.1. ...'); body-text mentions do not.

    The whole block is taken so a caption that wraps onto a second line is kept whole.
    """
    found = []
    for pno in range(len(doc)):
        for block in doc[pno].get_text("dict")["blocks"]:
            lines = []
            for line in block.get("lines", []):
                spans = [s for s in line["spans"] if s["text"].strip()]
                if spans:
                    lines.append(" ".join(s["text"].strip() for s in spans))
            text = re.sub(r"\s+([-–,.;:?)])", r"\1", re.sub(r"\s+", " ", " ".join(lines))).strip()
            text = re.sub(r"(\w)- (\w)", r"\1-\2", text)  # "two- dimensional" -> "two-dimensional"
            m = CAPTION_RE.match(text)
            if m:
                found.append({"kind": m.group(1), "label": f"{m.group(1)} {m.group(2)}",
                              "caption": m.group(3), "page": pno + 1})
    return found


def merge_wrapped_rows(rows):
    """Best-effort join of cells that wrapped onto a second line. CHECK BY HAND."""
    merged = []
    for row in rows:
        row = [(c or "").strip() for c in row]
        empty = sum(1 for c in row if not c)
        is_continuation = merged and empty >= len(row) // 2 and any(row)
        if is_continuation:
            prev = merged[-1]
            for j, cell in enumerate(row):
                if cell:
                    joiner = "" if prev[j].endswith("-") else " "
                    prev[j] = (prev[j][:-1] if prev[j].endswith("-") else prev[j]) + joiner + cell
                    prev[j] = prev[j].strip()
        else:
            merged.append(row)
    return merged


def to_markdown(rows):
    if not rows:
        return "(no rows found)\n"
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |", "|" + " --- |" * width]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(out) + "\n"


def main(pdf_path):
    try:
        doc = pymupdf.open(pdf_path)
    except Exception as exc:  # unreadable / missing file
        sys.exit(f"Could not open PDF '{pdf_path}': {exc}")

    out = Path("debug")
    (out / "pages").mkdir(parents=True, exist_ok=True)
    (out / "figure_pages").mkdir(parents=True, exist_ok=True)

    for pno, page in enumerate(doc, start=1):
        (out / "pages" / f"page_{pno:02d}.txt").write_text(page.get_text(), encoding="utf-8")

    sections = find_sections(doc)
    with open(out / "sections.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["section", "pdf_page"])
        for title, page in sorted(sections.values(), key=lambda x: (x[1], x[0])):
            w.writerow([title, page])

    captions = find_captions(doc)
    with open(out / "inventory.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["label", "pdf_page", "section", "caption"])
        for c in captions:
            w.writerow([c["label"], c["page"], section_for_label(c["label"], sections), c["caption"]])

    md = ["# Table drafts: compare each one with the PDF and fix by hand\n"]
    for c in (c for c in captions if c["kind"] == "Table"):
        tables = doc[c["page"] - 1].find_tables().tables
        md.append(f"\n## {c['label']} (PDF p.{c['page']}, {section_for_label(c['label'], sections)})\n")
        md.append(f"Caption: {c['caption']}\n\n")
        if len(tables) != 1:
            md.append(f"WARNING: {len(tables)} tables detected on this page; pick the right one by hand.\n\n")
        for t in tables:
            md.append(to_markdown(merge_wrapped_rows(t.extract())))
    (out / "tables_draft.md").write_text("".join(md), encoding="utf-8")

    fig_md = ["# Figure descriptions: write each one from the rendered page, then check it\n",
              "\nRules: only what is visible in the figure or its caption; every label, number and axis;\n",
              "for trees/flows, every root-to-leaf path as an if/then rule. Mark 'Verified: yes' only after\n",
              "you have compared it with the page image yourself.\n"]
    for c in (c for c in captions if c["kind"] == "Figure"):
        fig_md.append(f"\n## {c['label']} (PDF p.{c['page']}, {section_for_label(c['label'], sections)})\n\n"
                      f"Caption: {c['caption']}\n\nImage: debug/figure_pages/page_{c['page']:02d}.png\n\n"
                      "Description: TODO\n\nVerified: no\n")
    (out / "figures_template.md").write_text("".join(fig_md), encoding="utf-8")

    for p in sorted({c["page"] for c in captions if c["kind"] == "Figure"}):
        doc[p - 1].get_pixmap(dpi=150).save(str(out / "figure_pages" / f"page_{p:02d}.png"))

    n_tab = sum(c["kind"] == "Table" for c in captions)
    n_fig = sum(c["kind"] == "Figure" for c in captions)
    print(f"pages: {len(doc)} | sections: {len(sections)} | tables: {n_tab} | figures: {n_fig}")
    print("Expected:  pages: 48 | sections: 41 | tables: 15 | figures: 18")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/Machine_Learning_Essentials.pdf")
