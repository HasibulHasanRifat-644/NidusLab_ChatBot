"""API tests with a fake LLM and a fake retriever (no API key or index needed).

They check the contract and error handling, not answer quality (that is run_eval.py).
Run: python -m pytest tests -q
"""
import json

import pytest
from fastapi.testclient import TestClient

from app import main
from app.answer import NOT_FOUND
from app.llm import LLMError

CHUNKS = [
    {"id": "c0001", "type": "figure", "label": "Figure 7.1.1", "section": "7.1 Decision Trees",
     "page": 33, "text": "[7.1 Decision Trees | PDF p.33 | figure] loan tree ..."},
    {"id": "c0002", "type": "text", "label": "", "section": "3.2 Fitting by Least Squares",
     "page": 16, "text": "[3.2 | PDF p.16 | text] price = 40 + 2.1 area - 1.5 age ..."},
]


class FakeRetriever:
    def __init__(self, score=0.8):
        self.score = score

    def label_matches(self, q):
        return []

    def search(self, q, k=6):
        return [(c, self.score) for c in CHUNKS]


class FakeLLM:
    def __init__(self, reply=None, fail=False):
        self.reply, self.fail = reply, fail

    def chat(self, system, user):
        if self.fail:
            raise LLMError("simulated outage")
        return self.reply


@pytest.fixture
def client(monkeypatch):
    def setup(retriever=None, llm=None):
        main.state.update({"retriever": retriever, "llm": llm, "problems": []})
        return TestClient(main.app)            # no "with": startup loading is skipped
    return setup


def test_empty_question_is_rejected(client):
    c = client(FakeRetriever(), FakeLLM("{}"))
    assert c.post("/ask", json={"question": "   "}).status_code == 422
    assert c.post("/ask", json={}).status_code == 422
    assert c.post("/ask", json={"question": "x" * 1001}).status_code == 422


def test_answer_uses_metadata_for_sources(client):
    reply = json.dumps({"found": True, "answer": "Rejected: debt ratio above 0.45.",
                        "used_chunks": ["c0001", "c9999"], "calculation": None})
    r = client(FakeRetriever(), FakeLLM(reply)).post("/ask", json={"question": "Approve? income 50k, debt 0.5"})
    assert r.status_code == 200
    assert r.json()["sources"] == [{"section": "7.1 Decision Trees", "page": 33,
                                    "type": "figure", "label": "Figure 7.1.1"}]   # c9999 ignored


def test_calculation_done_in_python(client):
    reply = json.dumps({"found": True, "answer": "Using the house-price model: {RESULT}.",
                        "used_chunks": ["c0002"],
                        "calculation": {"name": "linear_prediction",
                                        "args": {"intercept": 40, "unit": "thousand dollars",
                                                 "terms": [{"weight": 2.1, "value": 70},
                                                           {"weight": -1.5, "value": 5}]}}})
    r = client(FakeRetriever(), FakeLLM(reply)).post("/ask", json={"question": "Price of 70 m2, 5 years?"})
    assert "179.5 thousand dollars" in r.json()["answer"]


def test_not_found_returns_empty_sources(client):
    reply = json.dumps({"found": False, "answer": "", "used_chunks": [], "calculation": None})
    r = client(FakeRetriever(), FakeLLM(reply)).post("/ask", json={"question": "Capital of France?"})
    assert r.json() == {"answer": NOT_FOUND, "sources": []}


def test_low_score_refuses_without_llm(client):
    r = client(FakeRetriever(score=0.2), FakeLLM(fail=True)).post("/ask", json={"question": "Weather?"})
    assert r.status_code == 200 and r.json()["sources"] == []


def test_llm_outage_gives_503(client):
    r = client(FakeRetriever(), FakeLLM(fail=True)).post("/ask", json={"question": "What is ridge?"})
    assert r.status_code == 503


def test_unusable_llm_output_gives_503(client):
    r = client(FakeRetriever(), FakeLLM("not json at all")).post("/ask", json={"question": "What is ridge?"})
    assert r.status_code == 503


def test_missing_index_gives_503(client):
    r = client(None, FakeLLM("{}")).post("/ask", json={"question": "What is ridge?"})
    assert r.status_code == 503
    
    
def test_web_ui_is_served(client):
    r = client(FakeRetriever(), FakeLLM("{}")).get("/")
    assert r.status_code == 200
    assert "Machine Learning Essentials" in r.text


def test_ask_ui_returns_visuals_and_metrics(client):
    reply = json.dumps({"found": True, "answer": "Rejected.", "used_chunks": ["c0001"], "calculation": None})
    r = client(FakeRetriever(), FakeLLM(reply)).post("/ask/ui", json={"question": "Loan decision?"})
    assert r.status_code == 200
    body = r.json()
    assert len(body["visuals"]) == 1
    assert body["visuals"][0]["label"] == "Figure 7.1.1"
    assert body["metrics"]["total_ms"] >= 0
    assert body["metrics"]["total_tokens"] == 0


def test_ask_ui_refusal_has_empty_visuals(client):
    r = client(FakeRetriever(score=0.2), FakeLLM(fail=True)).post("/ask/ui", json={"question": "Weather?"})
    assert r.status_code == 200
    body = r.json()
    assert body["sources"] == [] and body["visuals"] == []
    assert body["metrics"]["llm_ms"] == 0
