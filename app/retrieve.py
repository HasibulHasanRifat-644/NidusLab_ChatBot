"""Search: direct label lookup + dense embeddings in a FAISS index.

Used by tests/retrieval_check.py now and by the /ask API later.
"""
import json
import re
from pathlib import Path

import numpy as np

INDEX_DIR = Path("data/index")
EMBED_MODEL = "BAAI/bge-small-en-v1.5"   # small, runs on CPU, no API key
TOP_K = 6

LABEL_RE = re.compile(r"\b(Table|Figure)\s+([A-Z0-9]+\.\d+\.\d+)", re.IGNORECASE)
EQUATION_RE = re.compile(r"\b(?:Equation|Eq\.?)\s*\(?(\d+\.\d+\.\d+)\)?", re.IGNORECASE)


def load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBED_MODEL)


def embed(model, texts):
    vecs = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(vecs, dtype="float32")


class Retriever:
    def __init__(self, index_dir=INDEX_DIR, model=None, embed_fn=None):
        import faiss
        meta_path, index_path = Path(index_dir) / "meta.json", Path(index_dir) / "faiss.index"
        if not meta_path.exists() or not index_path.exists():
            raise FileNotFoundError(f"Index not found in {index_dir}. Run: python ingest/build_index.py")
        self.chunks = json.loads(meta_path.read_text(encoding="utf-8"))
        self.index = faiss.read_index(str(index_path))
        self.model = model if (model is not None or embed_fn is not None) else load_model()
        self.embed_fn = embed_fn or (lambda texts: embed(self.model, texts))

    def label_matches(self, question):
        """Chunks whose label the question names, e.g. 'Table 3.5.1' or 'Equation 2.2.1'."""
        wanted = {f"{m.group(1).title()} {m.group(2).upper()}" for m in LABEL_RE.finditer(question)}
        wanted |= {f"Equation {m.group(1)}" for m in EQUATION_RE.finditer(question)}
        return [c for c in self.chunks if c["label"] in wanted or c.get("equation") in wanted]

    def search(self, question, k=TOP_K):
        """Return up to k (chunk, score) pairs, best first. Named labels always come first."""
        forced = self.label_matches(question)
        qvec = self.embed_fn([question])
        scores, ids = self.index.search(qvec, k + len(forced))
        results = [(c, 1.0) for c in forced]
        seen = {c["id"] for c in forced}
        for score, idx in zip(scores[0], ids[0]):
            if idx < 0:
                continue
            chunk = self.chunks[idx]
            if chunk["id"] not in seen:
                results.append((chunk, float(score)))
                seen.add(chunk["id"])
        return results[:max(k, len(forced))]
