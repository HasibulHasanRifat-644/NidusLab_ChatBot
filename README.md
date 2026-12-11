# Machine Learning Essentials RAG Chatbot (`niduslab-pdf-chatbot`)

A FastAPI-based Retrieval-Augmented Generation (RAG) chatbot and web interface grounded strictly in the 48-page textbook *Machine Learning Essentials*.

---

## Main Design Choices

- **Tables (`data/curated/tables.md`):** Plain PDF extraction flattens multi-column comparisons and loses row/column relationships. All **15** tables are stored as structured Markdown tables linked to their exact table number, caption, section, and PDF page so rows and columns remain intact inside a single chunk.
- **Figures (`data/curated/figures.md` & `app/static/figure_pages/`):** The 18 figures in the PDF are vector drawings rather than embedded image files, and key facts (such as decision-tree thresholds and ROC AUC values) appear only inside them. Each page containing a figure was rendered to PNG, manually inspected and transcribed into a verified searchable text description stored with its figure label, section, and page number—allowing the retriever to search figures without requiring a vision model at runtime, while the Web UI displays the matching rendered page alongside the description.
- **Chunking (`ingest/build_chunks.py`):** The corpus is split into **193** chunks (**156** text, **15** tables, **18** figures, **4** formulas; median **56** words). Rather than fixed-character splitting—which cuts tables, equations, or worked examples in half—prose is segmented along section and paragraph/example boundaries while every table, figure description, and numbered equation is kept atomic.
- **Retrieval (`app/retrieve.py`):** Uses `BAAI/bge-small-en-v1.5` (L2-normalized embeddings) with a CPU FAISS inner-product index (`TOP_K = 6`), paired with regex matching (`LABEL_RE` / `EQUATION_RE`) so explicit references like `Table A.1.1` or `Figure 7.1.1` are always retrieved.
- **Maths (`app/calculators.py`):** The LLM never performs arithmetic. For numerical questions, the LLM selects one of six Python calculators (`linear_prediction`, `bayes_posterior`, `sigmoid`, `softmax`, `odds_multiplier`, `classification_metrics`) and supplies extracted arguments; Python validates inputs, computes the exact result, and formats the step-by-step working.
- **Citations & Refusals (`app/answer.py`):** Citations (`section`, `page`, `type`, `label`) are built in Python from chunk metadata so the LLM cannot invent page numbers. A similarity pre-filter (`MIN_SCORE = 0.50`) blocks obvious off-topic questions without an LLM call, while the LLM's context-only `"found"` check refuses near-miss topics not covered in the book (`sources: []`) and pushes back on false premises.

---

## What Does Not Work Well Yet

1. **Yes/No Opening Polarity on Positively Phrased Rules (`T4`):** When asked *"Is dropout used when the network makes predictions?"*, the model answered *"Yes, all units are used when making predictions"* instead of starting with *"No"*, because the source passage phrases the rule positively (*"All units are used when making predictions"*).
2. **Non-Deterministic Calculator Bypass on Rounded Textbook Examples (`C6`):** When asked for softmax probabilities on scores (`2.0, 1.0, 0.1`) whose rounded percentages (`66%, 24%, 10%`) already appear verbatim in the text, the LLM occasionally copies the book's rounded numbers instead of invoking Python's `softmax` calculator (`65.9%, 24.2%, 9.9%`).
3. **Duplicate Units / Working Strings in `{RESULT}` Substitution (`C1`, `C2`, `C4`):** `linear_prediction` includes `"thousand dollars"` in its returned working string while the LLM also writes `"thousand dollars"` after `{RESULT}`, and in `C4` the LLM placed `{RESULT}` twice in one sentence, repeating the combined `precision; recall; F1` working string.

*(Full benchmark tables and iteration details are documented in `TEST_REPORT.md`.)*

---

## Project Structure

- `app/` — FastAPI app (`main.py`), retrieval (`retrieve.py`), Python calculators (`calculators.py`), grounded QA/refusal pipeline (`answer.py`), OpenAI-compatible LLM client (`llm.py`), and static Web UI (`static/index.html`, `static/figure_pages/`).
- `ingest/` — PDF text/page extractor (`extract_dump.py`), section-aware chunk builder (`build_chunks.py`), and FAISS index builder (`build_index.py`).
- `data/curated/` — Verified Markdown tables (`tables.md`), figure descriptions (`figures.md`), and equations (`formulas.md`).
- `data/index/` — Prebuilt FAISS index (`faiss.index`) and chunk metadata (`meta.json`).
- `tests/` — Unit and API contract tests (`test_calculators.py`, `test_api.py`), retrieval check (`retrieval_check.py`), 28-question benchmark (`questions.json`, `run_eval.py`), and evaluation results (`eval_results.md`, `eval_results.json`).
- `check_llm.py` — Standalone `.env` and LLM connectivity check.

---

## Setup & Running (Windows 11 + `.venv`)

1. **Create and activate the virtual environment:**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt