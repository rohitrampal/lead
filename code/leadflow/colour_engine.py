from __future__ import annotations


STATUS_COLOURS = {
    "Sent": "light_green",
    "Queued": "none",
    "Failed": "light_orange",
    "Bounced": "light_red",
    "Unsubscribed": "light_purple",
    "Skipped": "light_grey",
}


def colour_for_status(status: str) -> str:
    return STATUS_COLOURS.get(status, "none")

