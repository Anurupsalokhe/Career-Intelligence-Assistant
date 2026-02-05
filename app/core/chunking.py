from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    text: str
    chunk_id: str


def _split_on_headings(text: str) -> list[str]:
    # Common resume/JD patterns: headings in ALL CAPS, or lines ending with ':'
    lines = [ln.rstrip() for ln in text.splitlines()]
    blocks: list[str] = []
    cur: list[str] = []

    def flush():
        nonlocal cur
        if cur:
            blocks.append("\n".join(cur).strip())
            cur = []

    for ln in lines:
        stripped = ln.strip()
        if not stripped:
            cur.append("")
            continue

        is_heading = bool(re.fullmatch(r"[A-Z][A-Z0-9 \-/&]{2,}", stripped)) or stripped.endswith(":")
        if is_heading and cur:
            flush()
            cur.append(stripped)
        else:
            cur.append(stripped)

    flush()
    return [b for b in blocks if b.strip()]


def chunk_text(text: str, *, chunk_size: int = 900, overlap: int = 120) -> list[Chunk]:
    blocks = _split_on_headings(text)
    chunks: list[str] = []
    for b in blocks:
        b = re.sub(r"\n{3,}", "\n\n", b).strip()
        if len(b) <= chunk_size:
            chunks.append(b)
            continue
        # sentence-ish splitting fallback
        sentences = re.split(r"(?<=[.!?])\s+|\n+", b)
        buf = ""
        for s in sentences:
            s = s.strip()
            if not s:
                continue
            if len(buf) + len(s) + 1 <= chunk_size:
                buf = (buf + " " + s).strip()
            else:
                if buf:
                    chunks.append(buf)
                buf = s
        if buf:
            chunks.append(buf)

    # add overlap by sliding window on characters (simple, robust)
    out: list[Chunk] = []
    for i, ch in enumerate(chunks):
        if overlap <= 0 or i == 0:
            txt = ch
        else:
            prev = chunks[i - 1]
            txt = (prev[-overlap:] + "\n" + ch).strip()
        out.append(Chunk(text=txt, chunk_id=f"c{i:04d}"))
    return out
