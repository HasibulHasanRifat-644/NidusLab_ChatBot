"""FastAPI app: web UI (GET /), POST /ask, POST /ask/ui, and GET /health.

Run from the repo root:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/ (web UI) or http://127.0.0.1:8000/docs (Swagger).
"""
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from app.answer import answer_question
from app.llm import LLMClient, LLMError
from app.retrieve import Retriever

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("api")

STATIC_DIR = Path(__file__).resolve().parent / "static"
state = {"retriever": None, "llm": None, "problems": []}


@asynccontextmanager
async def lifespan(app):
    try:
        state["retriever"] = Retriever()
    except Exception as exc:                       # index missing / unreadable
        state["problems"].append(f"search index: {exc}")
        log.error("Could not load search index: %s", exc)
    try:
        state["llm"] = LLMClient()
    except Exception as exc:                       # missing key / settings
        state["problems"].append(f"LLM: {exc}")
        log.error("LLM not configured: %s", exc)
    yield


app = FastAPI(title="Machine Learning Essentials chatbot", lifespan=lifespan)

if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class AskRequest(BaseModel):
    question: str = Field(..., max_length=1000)

    @field_validator("question")
    @classmethod
    def not_empty(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("question must not be empty")
        return v


class Source(BaseModel):
    section: str
    page: int = Field(..., ge=1, le=48)
    type: Literal["text", "table", "figure", "formula"]
    label: str = ""


class AskResponse(BaseModel):
    answer: str
    sources: List[Source]


class Visual(BaseModel):
    section: str
    page: int = Field(..., ge=1, le=48)
    type: Literal["table", "figure", "formula"]
    label: str = ""
    content: str
    image_url: Optional[str] = None


class Metrics(BaseModel):
    retrieval_ms: float
    llm_ms: float
    total_ms: float
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost_usd: float
    model: str = ""


class AskUIResponse(AskResponse):
    visuals: List[Visual] = Field(default_factory=list)
    metrics: Metrics


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index():
    page = STATIC_DIR / "index.html"
    if not page.is_file():
        raise HTTPException(404, "Web UI not found.")
    return HTMLResponse(page.read_text(encoding="utf-8"))


@app.get("/health")
def health():
    ok = state["retriever"] is not None and state["llm"] is not None
    return {"status": "ok" if ok else "degraded", "index_loaded": state["retriever"] is not None,
            "llm_configured": state["llm"] is not None, "problems": state["problems"]}


def _require_ready():
    if state["retriever"] is None:
        raise HTTPException(503, "Search index not loaded. Run ingest/build_chunks.py and ingest/build_index.py.")
    if state["llm"] is None:
        raise HTTPException(503, "LLM not configured. Check LLM_API_KEY, LLM_BASE_URL and LLM_MODEL in .env.")


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    _require_ready()
    try:
        return answer_question(req.question, state["retriever"], state["llm"])
    except LLMError as exc:
        log.error("LLM failure: %s", exc)
        raise HTTPException(503, "The language model service is unavailable. Please try again.")


@app.post("/ask/ui", response_model=AskUIResponse)
def ask_ui(req: AskRequest):
    _require_ready()
    try:
        return answer_question(req.question, state["retriever"], state["llm"], include_details=True)
    except LLMError as exc:
        log.error("LLM failure: %s", exc)
        raise HTTPException(503, "The language model service is unavailable. Please try again.")