from __future__ import annotations

import os
import json
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    client_id: str
    license_key_hash: str
    platform: str
    plan_state: str
    trial_end: str
    spoc_email: str
    smtp_user: str
    smtp_pass: str
    sheet_id: str
    excel_file_id: str
    db_url: str
    tracking_domain: str
    sqlite_path: str
    supabase_key: str
    encryption_key: str
    google_service_account_json: str
    ms_tenant_id: str
    ms_client_id: str
    ms_client_secret: str
    ms_site_id: str
    ms_drive_id: str


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required env var: {name}")
    return value


def load_settings() -> Settings:
    load_dotenv()
    platform = _required("TK_PLATFORM").lower()
    if platform not in {"google", "microsoft"}:
        raise ValueError("TK_PLATFORM must be 'google' or 'microsoft'")
    sheet_id = os.getenv("TK_SHEET_ID", "").strip()
    excel_file_id = os.getenv("TK_EXCEL_FILE_ID", "").strip()
    if platform == "google" and not sheet_id:
        raise ValueError("Missing required env var for google platform: TK_SHEET_ID")
    if platform == "microsoft" and not excel_file_id:
        raise ValueError("Missing required env var for microsoft platform: TK_EXCEL_FILE_ID")
    google_service_account_json = os.getenv("TK_GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()
    ms_tenant_id = os.getenv("TK_MS_TENANT_ID", "").strip()
    ms_client_id = os.getenv("TK_MS_CLIENT_ID", "").strip()
    ms_client_secret = os.getenv("TK_MS_CLIENT_SECRET", "").strip()
    ms_site_id = os.getenv("TK_MS_SITE_ID", "").strip()
    ms_drive_id = os.getenv("TK_MS_DRIVE_ID", "").strip()
    if platform == "google" and not google_service_account_json:
        raise ValueError("Missing required env var for google platform: TK_GOOGLE_SERVICE_ACCOUNT_JSON")
    if platform == "microsoft":
        missing = []
        if not ms_tenant_id:
            missing.append("TK_MS_TENANT_ID")
        if not ms_client_id:
            missing.append("TK_MS_CLIENT_ID")
        if not ms_client_secret:
            missing.append("TK_MS_CLIENT_SECRET")
        if not ms_site_id:
            missing.append("TK_MS_SITE_ID")
        if not ms_drive_id:
            missing.append("TK_MS_DRIVE_ID")
        if missing:
            raise ValueError(
                "Missing required env vars for microsoft platform: " + ", ".join(missing)
            )
    return Settings(
        client_id=_required("TK_CLIENT_ID"),
        license_key_hash=_required("TK_LICENSE_KEY_HASH"),
        platform=platform,
        plan_state=_required("TK_PLAN_STATE"),
        trial_end=_required("TK_TRIAL_END"),
        spoc_email=_required("TK_SPOC_EMAIL"),
        smtp_user=_required("TK_SMTP_USER"),
        smtp_pass=_required("TK_SMTP_PASS"),
        sheet_id=sheet_id,
        excel_file_id=excel_file_id,
        db_url=_required("TK_DB_URL"),
        tracking_domain=_required("TK_TRACKING_DOMAIN"),
        sqlite_path=_required("TK_SQLITE_PATH"),
        supabase_key=_required("SUPABASE_KEY"),
        encryption_key=_required("ENCRYPTION_KEY"),
        google_service_account_json=google_service_account_json,
        ms_tenant_id=ms_tenant_id,
        ms_client_id=ms_client_id,
        ms_client_secret=ms_client_secret,
        ms_site_id=ms_site_id,
        ms_drive_id=ms_drive_id,
    )


def google_service_account_info(settings: Settings) -> dict:
    try:
        return json.loads(settings.google_service_account_json)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid TK_GOOGLE_SERVICE_ACCOUNT_JSON payload") from exc

