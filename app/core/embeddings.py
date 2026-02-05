from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import httpx
from sentence_transformers import SentenceTransformer

from app.core.config import settings


class Embeddings(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]:
        ...


@dataclass
class LocalSentenceTransformerEmbeddings:
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2"

    def __post_init__(self) -> None:
        self._model = SentenceTransformer(self.model_name)

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(texts, normalize_embeddings=True)
        return [v.tolist() for v in vectors]


@dataclass
class OpenAIEmbeddings:
    api_key: str
    model: str

    def embed(self, texts: list[str]) -> list[list[float]]:
        # Uses OpenAI embeddings endpoint via httpx (minimal dependency).
        # Works with OpenAI or any OpenAI-compatible provider.
        url = "https://api.openai.com/v1/embeddings"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {"model": self.model, "input": texts}
        with httpx.Client(timeout=60) as client:
            r = client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
        return [d["embedding"] for d in data["data"]]


def get_embeddings() -> Embeddings:
    if settings.embedding_provider == "openai":
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required for EMBEDDING_PROVIDER=openai")
        return OpenAIEmbeddings(api_key=settings.openai_api_key, model=settings.openai_embedding_model)
    return LocalSentenceTransformerEmbeddings()
