from __future__ import annotations

from pydantic import BaseModel, Field


class IngestResponse(BaseModel):
    doc_id: str
    kind: str
    n_chunks: int
    collection: str
    extracted_path: str


class AskRequest(BaseModel):
    session_id: str = Field(default="default", description="Client-defined conversation/session id")
    question: str
    resume_doc_id: str = Field(description="Doc id returned by resume upload")
    job_doc_id: str = Field(description="Doc id returned by job upload")


class AskResponse(BaseModel):
    answer: str
    resume_chunks: int
    job_chunks: int
