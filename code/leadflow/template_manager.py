from __future__ import annotations


def template_health_score(times_used: int, bounce_count: int, unsub_count: int) -> float:
    if times_used <= 0:
        return 100.0
    bounce_pct = (bounce_count / times_used) * 100
    unsub_pct = (unsub_count / times_used) * 100
    return max(0.0, 100 - (bounce_pct * 50) - (unsub_pct * 50))


def template_status(score: float, times_used: int) -> tuple[str, str]:
    if times_used < 50:
        return ("Active", "Running")
    if score >= 70:
        return ("Active", "Running")
    if score >= 40:
        return ("Watch", "Check Copy")
    return ("Paused", "Change Copy")

