from __future__ import annotations


def evaluate_spam_rate(spam_rate: float, warning: float, critical: float) -> dict[str, object]:
    if spam_rate > critical:
        return {"action": "STOP_SENDS", "send_multiplier": 0.0}
    if spam_rate > warning:
        return {"action": "REDUCE", "send_multiplier": 0.5}
    return {"action": "NORMAL", "send_multiplier": 1.0}


def can_send(daily_sent: int, daily_limit: int, bounce_rate: float, bounce_critical: float) -> bool:
    if daily_sent >= daily_limit:
        return False
    if bounce_rate >= bounce_critical:
        return False
    return True

