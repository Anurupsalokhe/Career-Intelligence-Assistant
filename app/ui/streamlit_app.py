from __future__ import annotations

import os
from dataclasses import dataclass

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://api:8000")  # docker compose default
if os.getenv("RUN_LOCAL", "false").lower() == "true":
    API_URL = "http://localhost:8000"


@dataclass
class DocRef:
    doc_id: str
    collection: str
    kind: str


st.set_page_config(page_title="Career Intelligence Assistant", layout="wide")
st.title("Career Intelligence Assistant")
st.caption("Upload a resume + multiple job descriptions, then ask fit/gap/interview questions.")

if "resume" not in st.session_state:
    st.session_state["resume"] = None
if "jobs" not in st.session_state:
    st.session_state["jobs"] = []
if "selected_job" not in st.session_state:
    st.session_state["selected_job"] = None

col1, col2 = st.columns(2)

with col1:
    st.subheader("1) Upload resume")
    resume_file = st.file_uploader("Resume (PDF/DOCX/TXT)", type=["pdf", "docx", "txt", "md"])
    if st.button("Upload resume", disabled=resume_file is None):
        with httpx.Client(timeout=120) as client:
            r = client.post(
                f"{API_URL}/upload/resume",
                files={"file": (resume_file.name, resume_file.getvalue(), resume_file.type)},
            )
        if r.status_code != 200:
            st.error(r.text)
        else:
            data = r.json()
            st.session_state["resume"] = DocRef(doc_id=data["doc_id"], collection=data["collection"], kind="resume")
            st.success(f"Resume ingested. doc_id={data['doc_id']} chunks={data['n_chunks']}")

with col2:
    st.subheader("2) Upload job posting(s)")
    job_file = st.file_uploader("Job description (PDF/DOCX/TXT)", type=["pdf", "docx", "txt", "md"], key="job_upl")
    if st.button("Upload job", disabled=job_file is None):
        with httpx.Client(timeout=120) as client:
            r = client.post(
                f"{API_URL}/upload/job",
                files={"file": (job_file.name, job_file.getvalue(), job_file.type)},
            )
        if r.status_code != 200:
            st.error(r.text)
        else:
            data = r.json()
            st.session_state["jobs"].append(DocRef(doc_id=data["doc_id"], collection=data["collection"], kind="job"))
            st.success(f"Job ingested. doc_id={data['doc_id']} chunks={data['n_chunks']}")

st.divider()

st.subheader("3) Ask questions")

if not st.session_state["resume"]:
    st.info("Upload a resume to begin.")
else:
    jobs = st.session_state["jobs"]
    if not jobs:
        st.info("Upload at least one job posting.")
    else:
        job_labels = [f"{i+1}. doc_id={j.doc_id}" for i, j in enumerate(jobs)]
        selected = st.selectbox("Select job", options=list(range(len(jobs))), format_func=lambda i: job_labels[i])
        st.session_state["selected_job"] = jobs[selected]

        question = st.text_area(
            "Question",
            value="How does my experience align with this job? What are my biggest gaps and how do I fix them?",
            height=100,
        )
        session_id = st.text_input("Session id (keeps chat context)", value="default")

        if st.button("Ask"):
            payload = {
                "session_id": session_id,
                "question": question,
                "resume_doc_id": st.session_state["resume"].doc_id,
                "job_doc_id": st.session_state["selected_job"].doc_id,
            }
            with httpx.Client(timeout=180) as client:
                r = client.post(f"{API_URL}/ask", json=payload)
            if r.status_code != 200:
                st.error(r.text)
            else:
                data = r.json()
                st.markdown(data["answer"])
                st.caption(f"Retrieved: resume_chunks={data['resume_chunks']}, job_chunks={data['job_chunks']}")
