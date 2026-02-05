from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from loguru import logger

from app.core.chunking import chunk_text
from app.core.config import settings
from app.core.embeddings import get_embeddings
from app.core.parsing import load_any_document, redact_pii
from app.core.vectorstore import collection_name, get_store


def _sha1_bytes(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()  # noqa: S324 (non-cryptographic id is fine)


@dataclass(frozen=True)
class IngestResult:
    doc_id: str
    kind: str  # resume | job
    n_chunks: int
    collection: str
    extracted_path: str


def save_upload(kind: str, filename: str, content: bytes) -> Path:
    doc_id = _sha1_bytes(content)[:12]
    uploads_dir = settings.data_dir / "uploads" / kind
    uploads_dir.mkdir(parents=True, exist_ok=True)
    safe_name = filename.replace("/", "_").replace("\\", "_")
    path = uploads_dir / f"{doc_id}__{safe_name}"
    path.write_bytes(content)
    return path


def ingest_file(kind: str, path: Path) -> IngestResult:
    raw = load_any_document(path)
    text = redact_pii(raw) if settings.redact_pii else raw

    chunks = chunk_text(text, chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)
    embedder = get_embeddings()
    vectors = embedder.embed([c.text for c in chunks])

    doc_id = path.name.split("__", 1)[0]
    col_name = collection_name(kind, doc_id)

    store = get_store()
    store.upsert(
        collection=col_name,
        ids=[c.chunk_id for c in chunks],
        documents=[c.text for c in chunks],
        embeddings=vectors,
        metadatas=[{"doc_id": doc_id, "kind": kind, "source": str(path)} for _ in chunks],
    )

    extracted_dir = settings.data_dir / "extracted"
    extracted_dir.mkdir(parents=True, exist_ok=True)
    extracted_path = extracted_dir / f"{kind}__{doc_id}.txt"
    extracted_path.write_text(text, encoding="utf-8")

    logger.info(f"Ingested {kind} doc_id={doc_id} chunks={len(chunks)} collection={col_name}")
    return IngestResult(
        doc_id=doc_id,
        kind=kind,
        n_chunks=len(chunks),
        collection=col_name,
        extracted_path=str(extracted_path),
    )
