from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass

MAX_TURNS = 8  # store last N turns


@dataclass(frozen=True)
class Turn:
    role: str  # user | assistant
    content: str


class ConversationStore:
    def __init__(self) -> None:
        self._sessions: dict[str, deque[Turn]] = defaultdict(lambda: deque(maxlen=MAX_TURNS * 2))

    def add(self, session_id: str, role: str, content: str) -> None:
        self._sessions[session_id].append(Turn(role=role, content=content))

    def brief_history(self, session_id: str) -> str:
        turns = list(self._sessions.get(session_id, []))
        lines: list[str] = []
        for t in turns[-MAX_TURNS * 2 :]:
            prefix = "User" if t.role == "user" else "Assistant"
            lines.append(f"{prefix}: {t.content}")
        return "\n".join(lines).strip()


store = ConversationStore()
