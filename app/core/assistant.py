from __future__ import annotations

from dataclasses import dataclass

from loguru import logger

from app.core.config import settings
from app.core.memory import store as convo
from app.core.prompts import PromptInput, build_prompt
from app.core.retrieval import retrieve
from app.llm.providers import get_llm


@dataclass(frozen=True)
class AnswerResult:
    answer: str
    resume_chunks: int
    job_chunks: int


def answer_question(*, session_id: str, question: str, resume_collection: str, job_collection: str) -> AnswerResult:
    # Retrieve evidence
    resume_hits = retrieve(resume_collection, question, top_k=settings.top_k)
    job_hits = retrieve(job_collection, question, top_k=settings.top_k)

    resume_evidence = "\n\n".join([f"[R{i+1} score={h.score:.3f}] {h.text}" for i, h in enumerate(resume_hits)])
    job_evidence = "\n\n".join([f"[J{i+1} score={h.score:.3f}] {h.text}" for i, h in enumerate(job_hits)])

    history = convo.brief_history(session_id)
    messages = build_prompt(
        PromptInput(
            question=question,
            resume_evidence=resume_evidence,
            job_evidence=job_evidence,
            chat_history=history,
        )
    )

    llm = get_llm()
    logger.info(f"LLM call: session={session_id} resume_col={resume_collection} job_col={job_collection}")
    out = llm.chat(messages)

    convo.add(session_id, "user", question)
    convo.add(session_id, "assistant", out)

    return AnswerResult(answer=out, resume_chunks=len(resume_hits), job_chunks=len(job_hits))
