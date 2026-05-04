from __future__ import annotations

POINTS = {
    "E1_SENT": 5,
    "E2_SENT": 5,
    "E3_SENT": 5,
    "E4_SENT": 5,
    "E5_SENT": 5,
    "E6_SENT": 10,
    "REPLY_DETECTED": 50,
    "WA1_SENT": 10,
    "WA2_SENT": 10,
    "WA3_SENT": 10,
    "UNSUBSCRIBED": -100,
    "BOUNCED": -50,
}


def apply_event(score: int, event_type: str) -> int:
    return score + POINTS.get(event_type, 0)


def priority_for(score: int, explicit: str | None = None) -> str:
    if explicit:
        return explicit
    if score >= 51:
        return "BURNING"
    if score >= 31:
        return "HOT"
    if score >= 16:
        return "WARM"
    return "COLD"

