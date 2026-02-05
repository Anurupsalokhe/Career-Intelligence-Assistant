# Career Intelligence Assistant (Option 4)

A small, well-engineered **Career Intelligence Assistant** that:
- Ingests **one resume** + **multiple job descriptions**
- Builds a per-document **vector index** (local by default)
- Answers questions like:
  - “How does my experience align with Job #2?”
  - “What skills am I missing for this role?”
  - “Write interview prep questions based on gaps”
- Provides a minimal UI (Streamlit) + an API (FastAPI)

> This repo is built for the **Option 4** assignment requirements. fileciteturn0file0

---

## Quick start

### 1) Prereqs
- Python 3.11+
- (Optional) Docker

### 2) Local run

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env
```

Run API:
```bash
uvicorn app.api.main:app --reload --port 8000
```

Run UI:
```bash
streamlit run app/ui/streamlit_app.py
```

Open:
- UI: http://localhost:8501
- API docs: http://localhost:8000/docs

### 3) Docker run (optional)
```bash
docker compose up --build
```
- UI: http://localhost:8501
- API: http://localhost:8000/docs

---

## Architecture overview

**High-level flow**
1. Upload resume (PDF/DOCX/TXT) → extract text → chunk → embed → store in vector db
2. Upload job postings (same formats) → same indexing (each job has its own index)
3. Chat/question endpoint:
   - Detect which job(s) are referenced (or use selected job)
   - Retrieve top-k relevant chunks from resume + job
   - Build a prompt with: user question, retrieved evidence, structured system instructions
   - Call LLM provider (OpenAI by default; Ollama supported)

**Components**
- `app/api/` – FastAPI endpoints, request/response models
- `app/core/` – ingestion, chunking, retrieval, prompt building, conversation memory
- `app/llm/` – provider abstraction: OpenAI and Ollama (OpenAI-compatible)
- `app/ui/` – Streamlit UI for uploads, job selection, and chat
- `data/` – runtime storage (local): uploads, extracted text, and Chroma indices

**Simple diagram**
```
[Streamlit UI] ---> [FastAPI API]
       |                |
  upload docs        ingest/index
       |                |
       v                v
   [Uploads]        [Chroma DB]
       |                |
       +---- chat ----> [Retriever] -> [Prompt] -> [LLM] -> answer
```

---

## RAG/LLM approach & decisions

### Chunking
- Strategy: **recursive, structure-aware** chunking on headings/newlines, then sentence fallback.
- Defaults: `chunk_size=900`, `overlap=120` (tuned for resumes/JDs which are short but dense).
- Why: resumes often have bullet lists; too-small chunks lose context; too-large reduces retrieval precision.

### Embeddings
- Default: `sentence-transformers/all-MiniLM-L6-v2` (fast, local, great baseline).
- Optional: OpenAI embeddings (set `EMBEDDING_PROVIDER=openai`).
- Why: assignment wants repeatable setup; local baseline avoids requiring an API key.

### Vector DB
- **Chroma (local persistent)** with one collection per document.
- Why: trivial persistence; good developer ergonomics; adequate for assignment scale.

### Retrieval
- Hybrid-ish baseline:
  - Dense retrieval via Chroma similarity
  - Simple “must include” keyword boost for critical skills (optional toggle)
- Top-k: 6 from resume + 6 from job posting (can be tuned).

### Prompt & context management
- System prompt forces:
  - cite evidence snippets in a “Why I think this” section
  - separate *facts* vs *inferences*
  - produce a structured JSON-ish summary for UI (fit score, gaps, interview topics)
- Conversation memory:
  - stores last N user/assistant turns per session id
  - adds only **brief** chat history to avoid context bloat

### Guardrails
- Prevent hallucinated claims about the resume:
  - model must quote/refer to retrieved resume lines for factual assertions
  - if evidence is missing, it must say “not found in resume/job text”
- PII handling:
  - uploads stored locally under `data/` (gitignored)
  - optional redaction pass (emails/phones) before sending to LLM if enabled

### Quality controls
- Built-in evaluation script `scripts/eval_smoke.py`:
  - runs a few canned queries against sample docs
  - checks output schema keys exist and evidence is present

### Observability
- Structured logging (JSON) + request ids
- `/healthz` endpoint
- Prompts and retrieval metadata can be optionally persisted for debugging (disabled by default)

---

## Engineering standards followed
- Type hints + pydantic models
- `ruff` + `black` formatting
- Unit tests with `pytest`
- Reproducible local env with pinned requirements
- Docker & docker-compose

(What I skipped on purpose: full auth, multi-tenant isolation, and long-term storage encryption—documented below.)

---

## Productionizing & scaling (AWS/GCP/Azure)
If I had to deploy this on a hyperscaler:
1. **Storage**
   - Uploads → object storage (S3/GCS/Blob) with server-side encryption
   - Vector DB → managed (Pinecone/Weaviate/pgvector on managed Postgres)
2. **Compute**
   - API service on ECS/GKE/AKS
   - Separate ingestion workers on a queue (SQS/PubSub/ServiceBus)
3. **Security**
   - Auth (OIDC), per-user namespaces/collections, data retention controls
   - Secret management (AWS Secrets Manager, etc.)
4. **Observability**
   - OpenTelemetry traces, metrics (p95 latency), prompt-token monitoring
5. **Cost controls**
   - caching embeddings, batching, and optional smaller model for “quick answers”

---

## How I used AI tools in development
- Used an AI assistant to:
  - draft initial module layout and API shapes
  - generate boilerplate tests and Docker setup
- Then I:
  - simplified dependency graph
  - added explicit guardrails and evidence formatting
  - wrote evaluation and logging to ensure repeatability

---

## What I’d do differently with more time
- Add a small “ground-truth” evaluation dataset + regression tests
- Implement better parsing for complex PDF layouts
- Add a skill taxonomy + normalization (e.g., “K8s” == “Kubernetes”)
- Add multi-resume support with user accounts & proper access controls
"# Career-Intelligence-Assistant" 
