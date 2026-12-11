"""Step 3: embed every chunk and store it in a FAISS index.

Run from the repo root (after build_chunks.py):
    python ingest/build_index.py

Writes data/index/faiss.index and data/index/meta.json (row i of the index = meta[i]).
The first run downloads the embedding model (~130 MB) from Hugging Face.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.retrieve import EMBED_MODEL, INDEX_DIR, embed, load_model  # noqa: E402

CHUNKS = Path("data/chunks.json")


def build(chunks, vectors, index_dir=INDEX_DIR):
    import faiss
    index = faiss.IndexFlatIP(vectors.shape[1])   # exact search; vectors are normalised -> cosine
    index.add(vectors)
    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(index_dir / "faiss.index"))
    (index_dir / "meta.json").write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")
    return index


def main():
    if not CHUNKS.exists():
        sys.exit(f"{CHUNKS} not found. Run: python ingest/build_chunks.py")
    chunks = json.loads(CHUNKS.read_text(encoding="utf-8"))
    model = load_model()
    vectors = embed(model, [c["text"] for c in chunks])
    index = build(chunks, vectors)
    print(f"indexed {index.ntotal} chunks with {EMBED_MODEL} (dim {vectors.shape[1]}) -> {INDEX_DIR}")


if __name__ == "__main__":
    main()
