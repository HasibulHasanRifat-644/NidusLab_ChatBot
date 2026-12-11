# \# AI Tool Usage Disclosure

# 

# \## 1. Tools Used \& Activity Log

# 

# | Date | Tool | How AI Assisted | Human Verification \& Changes |

# | --- | --- | --- | --- |

# | 7 Dec 2026 | Claude | Analyzed the assignment requirements and textbook structure; drafted an initial architecture proposal. | Reviewed proposal against hardware limits (Windows 11, 4 GB RAM) and textbook contents. |

# | 10 Dec 2026 | ChatGPT, Gemini, Perplexity, Claude | Generated and compared four architectural options for PDF ingestion, retrieval, and arithmetic grounding. | Selected a lightweight CPU-friendly FAISS + `BAAI/bge-small-en-v1.5` pipeline with deterministic Python calculators. |

# | 10 Dec 2026 | Claude | Drafted ingestion scripts (`ingest/extract\_dump.py`, `ingest/build\_chunks.py`, `ingest/build\_index.py`), core FastAPI modules (`app/`), and test suites (`tests/`). | Audited all 15 curated tables, 18 figure descriptions, and 4 equations against the 48-page PDF; inspected `debug/chunks\_review.md`. |

# | 11 Dec 2026 | Google Gemini | Assisted with `.env` API debugging (`check\_llm.py`), evaluation failure analysis (`tests/eval\_results.md`), bonus Web UI (`app/static/index.html`, `POST /ask/ui`), and documentation formatting. | Verified all changes locally via `python -m pytest -v` (21 passed), `tests/run\_eval.py` (28 questions), and live browser testing. |

# 

# \---

# 

# \## 2. AI Mistakes Caught \& Corrected

# 

# 1\. \*\*Missed lowercase section heading (`6.1 k-Nearest Neighbours`):\*\*

# &#x20;  - \*Issue:\* The initial PDF heading regex missed Section 6.1 because `"k-Nearest Neighbours"` begins with a lowercase `"k"` and splits across lines in the PDF dump.

# &#x20;  - \*How caught \& fixed:\* Caught by comparing parsed section counts against PDF page 29 and updating the heading pattern in `ingest/build\_chunks.py`.

# 2\. \*\*Over-broad spacing fix broke section/caption detection:\*\*

# &#x20;  - \*Issue:\* An initial fix for `"k -Nearest"` spacing inadvertently broke section and caption matching, dropping detected sections from 41 down to 1.

# &#x20;  - \*How caught \& fixed:\* Caught immediately by the ingestion script's expected-vs.-actual count assertions and narrowed to a targeted replacement.

# 3\. \*\*Recommended deprecated Groq models (`Llama 3.3 / Mixtral`):\*\*

# &#x20;  - \*Issue:\* An early setup suggestion listed deprecated/decommissioned model IDs on Groq.

# &#x20;  - \*How caught \& fixed:\* Checked the provider's active model list, added `check\_llm.py`, and configured Google AI Studio (`gemini-3.5-flash-lite`) via `.env`.

# 4\. \*\*Embedding-dependent refusal threshold (`MIN\_SCORE = 0.50`):\*\*

# &#x20;  - \*Issue:\* During early testing with a TF-IDF stand-in before downloading `BAAI/bge-small-en-v1.5`, similarity scores ran much lower and caused `MIN\_SCORE = 0.50` to refuse valid in-book questions.

# &#x20;  - \*How caught \& fixed:\* Verified score distributions (`0.673–0.847` for in-book queries) using `tests/retrieval\_check.py` with `BAAI/bge-small-en-v1.5` and documented that `MIN\_SCORE` is calibrated specifically to that embedding model.

# 5\. \*\*Markdown link formatting pasted into `.env`:\*\*

# &#x20;  - \*Issue:\* `LLM\_BASE\_URL` was initially copied with Markdown link syntax (`\[https://...](https://...)`), causing connection failures.

# &#x20;  - \*How caught \& fixed:\* Diagnosed with `python check\_llm.py` and replaced with the plain URL string.

# 

# \---

# 

# \## 3. AI Ideas Rejected

# 

# 1\. \*\*Pure similarity-threshold refusal gate:\*\*

# &#x20;  - \*Why rejected:\* Using cosine similarity alone to reject out-of-book questions failed because `tests/retrieval\_check.py` showed out-of-book questions (`0.437–0.710`) overlap with in-book questions (`0.673–0.847`). `MIN\_SCORE = 0.50` was kept only as a pre-filter for obvious off-topic queries, while the LLM's context-only `"found"` check serves as the primary refusal gate.

# 2\. \*\*Token-by-token answer streaming and Docker Desktop packaging:\*\*

# &#x20;  - \*Why rejected:\* Streaming raw tokens conflicts with `app/answer.py`'s requirement to parse a complete JSON response, run Python calculators (`{RESULT}`), and attach metadata-verified citations before returning. Docker Desktop + WSL2 was skipped to avoid heavy memory overhead on a 4 GB RAM Windows 11 laptop.

