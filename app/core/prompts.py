from __future__ import annotations

from dataclasses import dataclass


SYSTEM_PROMPT = """You are a Career Intelligence Assistant.
You analyze a candidate resume against job descriptions using ONLY the provided evidence snippets.

Rules:
- If you cannot find evidence in retrieved snippets, say so explicitly.
- Do NOT invent employers, dates, degrees, or skills not present in the snippets.
- Provide output in the following structure:

1) Answer (direct, actionable)
2) Fit summary:
   - Fit score (0-100) with 1-2 sentence justification
   - Strengths (bullets)
   - Gaps / missing skills (bullets)
3) Interview prep:
   - 5 likely interview questions
   - 3 STAR stories the candidate should prepare (title + what to emphasize)
4) Why I think this (evidence):
   - Quote/point to relevant resume snippets
   - Quote/point to relevant job snippets
"""


@dataclass(frozen=True)
class PromptInput:
    question: str
    resume_evidence: str
    job_evidence: str
    chat_history: str


def build_prompt(inp: PromptInput) -> list[dict]:
    user = f"""User question:
{inp.question}

Chat history (brief):
{inp.chat_history}

Resume evidence snippets:
{inp.resume_evidence}

Job description evidence snippets:
{inp.job_evidence}
"""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]
