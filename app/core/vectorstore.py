from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.config import settings
from app.core.embeddings import Embeddings


@dataclass(frozen=True)
class DocIndex:
    doc_id: str
    collection_name: str


class ChromaStore:
    def __init__(self, persist_dir: Path) -> None:
        persist_dir.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(
            path=str(persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )

    def upsert(
        self,
        *,
        collection: str,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
    ) -> None:
        col = self._client.get_or_create_collection(name=collection)
        col.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)

    def query(
        self,
        *,
        collection: str,
        query_embeddings: list[list[float]],
        n_results: int,
        where: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        col = self._client.get_or_create_collection(name=collection)
        if where:
            return col.query(query_embeddings=query_embeddings, n_results=n_results, where=where)
        return col.query(query_embeddings=query_embeddings, n_results=n_results)



def store_root() -> Path:
    return settings.data_dir / "chroma"


def get_store() -> ChromaStore:
    return ChromaStore(store_root())


def collection_name(kind: str, doc_id: str) -> str:
    return f"{kind}__{doc_id}"
