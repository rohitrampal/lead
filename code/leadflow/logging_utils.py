from __future__ import annotations

import json
import logging
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "instance_id": getattr(record, "instance_id", "unknown"),
            "client_id": getattr(record, "client_id", "unknown"),
            "module": getattr(record, "module_name", record.module),
            "action": getattr(record, "action", ""),
            "outcome": getattr(record, "outcome", ""),
        }
        return json.dumps(payload)


def configure_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)

