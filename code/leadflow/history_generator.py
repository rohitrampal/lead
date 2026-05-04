from __future__ import annotations

import sqlite3

from leadflow.sheet_reader import SheetGateway


def generate_history_sheet(gateway: SheetGateway, sqlite_path: str, lead_id: str) -> str:
    with sqlite3.connect(sqlite_path) as conn:
        rows = conn.execute(
            """
            SELECT timestamp, lead_id, event_type, actor, event_detail, previous_value, new_value
            FROM activity_log WHERE lead_id = ? ORDER BY timestamp ASC
            """,
            (lead_id,),
        ).fetchall()
    sheet_name = f"History - {lead_id}"
    # Platform-specific sheet create/write operation is abstracted for future adapters.
    gateway.append_row("Dashboard", {"HistoryGenerated": sheet_name, "Rows": str(len(rows))})
    return sheet_name

