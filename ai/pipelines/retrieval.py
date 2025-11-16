from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Any

from ..clients import OllamaClient
from ..settings import AISettings
from ..vector_store import SimpleVectorStore, VectorItem


def load_sample_corpus() -> List[Dict[str, Any]]:
    # Placeholder corpus; in real use, fetch from DB (resumes, saved jobs, jobs)
    return [
        {"id": "job:1", "text": "Senior Python Engineer in Berlin working on FastAPI and SQLAlchemy.", "meta": {"type": "job"}},
        {"id": "job:2", "text": "Frontend React developer with Tailwind experience and Vite tooling.", "meta": {"type": "job"}},
        {"id": "resume:1", "text": "Resume highlights: React, Tailwind, Node.js, strong UI/UX sense.", "meta": {"type": "resume"}},
    ]


def build_index(index_dir: Path, settings: AISettings | None = None) -> int:
    settings = settings or AISettings.load("ai/.env.ai")
    client = OllamaClient(settings)

    corpus = load_sample_corpus()
    vectors: List[List[float]] = []
    items: List[VectorItem] = []

    for doc in corpus:
        emb = client.embed(doc["text"], model=settings.embedding_model)
        vectors.append(emb)
        items.append(VectorItem(id=doc["id"], text=doc["text"], meta=doc.get("meta", {})))

    store = SimpleVectorStore(index_dir)
    store.build(vectors, items)
    return len(items)


def search_index(index_dir: Path, query: str, top_k: int = 5, settings: AISettings | None = None):
    settings = settings or AISettings.load("ai/.env.ai")
    client = OllamaClient(settings)
    store = SimpleVectorStore(index_dir)
    store.load()
    qv = client.embed(query, model=settings.embedding_model)
    return store.search(qv, top_k=top_k)
