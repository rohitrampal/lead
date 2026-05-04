from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


Row = dict[str, Any]


@dataclass
class Event:
    event_type: str
    lead_ref: str
    points_applied: int = 0
    score_after: int | None = None
    metadata: dict[str, Any] | None = None
    created_at: datetime | None = None

