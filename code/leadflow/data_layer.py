from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from leadflow.types import Event


FORBIDDEN_FIELDS = {"email", "name", "phone", "lead_name", "raw_email", "raw_phone"}


def hash_email(email: str) -> str:
    normalized = email.strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def assert_no_raw_pii(payload: dict[str, Any]) -> None:
    fields = set(payload.keys())
    if fields.intersection(FORBIDDEN_FIELDS):
        raise ValueError("Raw PII field detected in payload")


@dataclass
class DataRepository:
    leads: dict[tuple[str, str], dict[str, Any]] = field(default_factory=dict)
    events: list[dict[str, Any]] = field(default_factory=list)
    templates: dict[tuple[str, str], dict[str, Any]] = field(default_factory=dict)
    audit_log: list[dict[str, Any]] = field(default_factory=list)

    def upsert_lead(self, client_id: str, lead_ref: str, data: dict[str, Any]) -> None:
        assert_no_raw_pii(data)
        key = (client_id, lead_ref)
        self.leads[key] = {**self.leads.get(key, {}), **data, "updated_at": utc_now()}

    def get_lead(self, client_id: str, lead_ref: str) -> dict[str, Any] | None:
        return self.leads.get((client_id, lead_ref))

    def append_event(self, client_id: str, event: Event) -> None:
        payload = {
            "client_id": client_id,
            "event_type": event.event_type,
            "lead_ref": event.lead_ref,
            "points_applied": event.points_applied,
            "score_after": event.score_after,
            "metadata": event.metadata or {},
            "created_at": event.created_at or utc_now(),
        }
        self.events.append(payload)

    def append_audit(self, client_id: str, action: str, details: dict[str, Any]) -> None:
        assert_no_raw_pii(details)
        self.audit_log.append(
            {
                "client_id": client_id,
                "action": action,
                "details": details,
                "created_at": utc_now(),
            }
        )


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)

