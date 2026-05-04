from __future__ import annotations

import hashlib
import hmac
import json


def verify_razorpay_signature(payload: dict, signature: str, secret: str) -> bool:
    body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(digest, signature)


def extract_license_state(payload: dict) -> str:
    status = str(payload.get("payload", {}).get("payment", {}).get("entity", {}).get("status", ""))
    return "active" if status == "captured" else "expired"

