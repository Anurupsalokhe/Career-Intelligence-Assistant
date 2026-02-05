from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.core.assistant import answer_question
from app.core.config import settings
from app.core.ingest import ingest_file, save_upload
from app.core.logging import configure_logging, set_request_id
from app.core.vectorstore import collection_name
from app.api.schemas import AskRequest, AskResponse, IngestResponse

configure_logging(settings.log_level)

app = FastAPI(title="Career Intelligence Assistant", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id(request, call_next):
    set_request_id(request.headers.get("x-request-id"))
    return await call_next(request)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/upload/resume", response_model=IngestResponse)
async def upload_resume(file: UploadFile = File(...)):
    content = await file.read()
    path = save_upload("resume", file.filename, content)
    try:
        res = ingest_file("resume", path)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(e)) from e
    return IngestResponse(**res.__dict__)


@app.post("/upload/job", response_model=IngestResponse)
async def upload_job(file: UploadFile = File(...)):
    content = await file.read()
    path = save_upload("job", file.filename, content)
    try:
        res = ingest_file("job", path)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(e)) from e
    return IngestResponse(**res.__dict__)


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    resume_col = collection_name("resume", req.resume_doc_id)
    job_col = collection_name("job", req.job_doc_id)

    # quick existence check: extracted file is the source of truth for ingestion
    extracted_resume = settings.data_dir / "extracted" / f"resume__{req.resume_doc_id}.txt"
    extracted_job = settings.data_dir / "extracted" / f"job__{req.job_doc_id}.txt"
    if not extracted_resume.exists():
        raise HTTPException(status_code=404, detail="Resume doc_id not found. Upload resume first.")
    if not extracted_job.exists():
        raise HTTPException(status_code=404, detail="Job doc_id not found. Upload job first.")

    out = answer_question(
        session_id=req.session_id,
        question=req.question,
        resume_collection=resume_col,
        job_collection=job_col,
    )
    return AskResponse(answer=out.answer, resume_chunks=out.resume_chunks, job_chunks=out.job_chunks)
