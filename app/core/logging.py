from __future__ import annotations

import json
import sys
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone

from loguru import logger

request_id_ctx: ContextVar[str] = ContextVar("request_id", default="")


def set_request_id(req_id: str | None = None) -> str:
    rid = req_id or str(uuid.uuid4())
    request_id_ctx.set(rid)
    return rid


def get_request_id() -> str:
    return request_id_ctx.get() or ""


def configure_logging(level: str = "INFO") -> None:
    logger.remove()

    def sink(message):
        record = message.record
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record["level"].name,
            "msg": record["message"],
            "module": record["module"],
            "function": record["function"],
            "line": record["line"],
            "request_id": get_request_id(),
        }
        if record["exception"]:
            payload["exception"] = str(record["exception"])
        sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")

    logger.add(sink, level=level)
