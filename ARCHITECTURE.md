# System Architecture — Machine Learning Essentials RAG Chatbot

## 1. High-Level Overview

`niduslab-pdf-chatbot` is a Retrieval-Augmented Generation (RAG) question-answering service and web application built with **FastAPI**, **FAISS**, **`BAAI/bge-small-en-v1.5`**, deterministic **Python calculators**, and an **OpenAI-compatible LLM client** configured for Google AI Studio (Gemini) or Groq. It answers questions strictly from *Machine Learning Essentials* (48 pages, 41 sections), attaches metadata-backed citations, delegates all arithmetic to Python, refuses out-of-book queries via a two-stage gate, and includes an interactive web UI with side-by-side table/figure inspection and token/latency tracking.

---

## 2. End-to-End Pipeline

```text
Offline Ingestion (ingest/)
  Textbook PDF ──► extract_dump.py ──► raw text + rendered figure PNGs (16 pages)
                                             │
  Curated MD (tables, figures, formulas) ────┼──► build_chunks.py ──► 193 chunks
                                                                            │
                                                   build_index.py ──────────┴──► data/index/faiss.index + meta.json

Online Query & Web UI (app/)
  User Question ──► Retriever (label regex + BAAI/bge-small-en-v1.5 + FAISS top-6)
                         │
                         ├──► [Best non-label score < 0.50 & no label match] ──► Immediate Refusal (0 LLM calls)
                         │
                         └──► LLMClient (OpenAI-compatible API, temperature=0)
                                   │
                                   ├──► JSON parse (+ 1 retry on invalid JSON)
                                   ├──► ["found": false] ──► Refusal (sources: [])
                                   ├──► calculators.run(name, args) ──► Deterministic Python math
                                   ├──► make_sources(used_chunks) ──► Metadata-only citations
                                   └──► make_visuals + metrics ──► Web UI side panel & latency/token bar