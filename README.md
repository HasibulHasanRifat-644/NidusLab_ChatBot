# Machine Learning Essentials RAG Chatbot (`niduslab-pdf-chatbot`)

A FastAPI-based Retrieval-Augmented Generation (RAG) chatbot and web interface grounded strictly in the textbook *Machine Learning Essentials* (48 pages). It combines FAISS + `BAAI/bge-small-en-v1.5` retrieval, deterministic Python calculators, metadata-backed citations, two-stage out-of-book refusals, and a side-by-side visual viewer for matched tables and figures.

---

## Project Structure

- `app/` — FastAPI application (`main.py`), retrieval (`retrieve.py`), Python calculators (`calculators.py`), grounded answer/refusal pipeline (`answer.py`), OpenAI-compatible LLM client (`llm.py`), and static Web UI (`static/index.html`, `static/figure_pages/`).
- `ingest/` — PDF dump extractor (`extract_dump.py`), section-aware chunk builder (`build_chunks.py`), and FAISS index builder (`build_index.py`).
- `data/curated/` — Verified Markdown tables (`tables.md`, 15 tables), figure descriptions (`figures.md`, 18 figures), and equations (`formulas.md`, 4 formulas).
- `data/index/` — Prebuilt FAISS vector index (`faiss.index`) and chunk metadata (`meta.json`, 193 chunks).
- `tests/` — Unit and API contract tests (`test_calculators.py`, `test_api.py`), retrieval diagnostic (`retrieval_check.py`), 28-question benchmark (`questions.json`, `run_eval.py`), and evaluation outputs (`eval_results.md`, `eval_results.json`).
- `check_llm.py` — Standalone `.env` and LLM connectivity verification script.

---

## Setup (Windows 11 + `.venv`)

1. **Create and activate the virtual environment** in PowerShell from the repository root:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt