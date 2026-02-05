from __future__ import annotations

import argparse
from pathlib import Path

from app.core.ingest import ingest_file
from app.core.assistant import answer_question
from app.core.vectorstore import collection_name


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--resume", required=True, help="Path to resume file (pdf/docx/txt)")
    p.add_argument("--job", required=True, help="Path to job description file")
    args = p.parse_args()

    r_path = Path(args.resume)
    j_path = Path(args.job)

    r = ingest_file("resume", r_path)
    j = ingest_file("job", j_path)

    out = answer_question(
        session_id="smoke",
        question="What are the top skill gaps? Provide concrete next steps and interview prep.",
        resume_collection=collection_name("resume", r.doc_id),
        job_collection=collection_name("job", j.doc_id),
    )
    print(out.answer)


if __name__ == "__main__":
    main()
