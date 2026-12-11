# Test & Evaluation Report — Machine Learning Essentials RAG Chatbot

## 1. Test Environment & Configuration

- **Target Textbook:** *Machine Learning Essentials* (Niduslab, December 2026, 48 PDF pages, 41 sections, Chapters 1–9 and Appendix A)
- **Indexed Corpus:** 193 chunks (`c0000`–`c0192`: 156 text passages, 15 Markdown tables, 18 figure descriptions across 16 rendered pages, 4 numbered formulas; median chunk size 56 words)
- **Embedding & Vector Store:** `BAAI/bge-small-en-v1.5` (L2-normalized `float32` vectors) + FAISS flat inner-product index (`TOP_K = 6`, `MIN_SCORE = 0.50`)
- **LLM Backend:** Google AI Studio OpenAI-compatible endpoint (`gemini-3.5-flash-lite`, `temperature = 0`)
- **Hardware / OS:** Windows 11 (64-bit), Intel Core i5-1035G4, 4.00 GB RAM, Python `.venv`

---

## 2. Automated Unit & API Contract Tests (`pytest`)

Command executed from the repository root:

```powershell
python -m pytest -v