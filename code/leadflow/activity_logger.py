from __future__ import annotations

import sqlite3
from datetime import datetime, timezone


class ActivityLogger:
    def __init__(self, sqlite_path: str):
        self.sqlite_path = sqlite_path

    def _conn(self) -> sqlite3.Connection:
        return sqlite3.connect(self.sqlite_path)

    def log(
        self,
        lead_id: str,
        lead_ref: str,
        event_type: str,
        actor: str,
        detail: str,
        previous: str = "",
        new: str = "",
    ) -> None:
        ts = datetime.now(tz=timezone.utc).isoformat()
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO activity_log
                (timestamp, lead_id, lead_ref, event_type, actor, event_detail, previous_value, new_value)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (ts, lead_id, lead_ref, event_type, actor, detail, previous, new),
            )
            conn.commit()

