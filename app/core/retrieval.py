from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.core.embeddings import get_embeddings
from app.core.vectorstore import get_store


@dataclass(frozen=True)
class RetrievedChunk:
    text: str
    score: float
    meta: dict[str, Any]


def retrieve(collection: str, query: str, *, top_k: int) -> list[RetrievedChunk]:
    embedder = get_embeddings()
    qv = embedder.embed([query])
    store = get_store()
    res = store.query(collection=collection, query_embeddings=qv, n_results=top_k)

    docs = res.get("documents", [[]])[0]
    dists = res.get("distances", [[]])[0]
    metas = res.get("metadatas", [[]])[0]

    # chroma returns smaller distance => closer; convert to similarity-ish score
    out: list[RetrievedChunk] = []
    for txt, dist, meta in zip(docs, dists, metas, strict=False):
        score = float(1.0 / (1.0 + float(dist)))
        out.append(RetrievedChunk(text=txt, score=score, meta=meta))
    return out
