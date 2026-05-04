#!/usr/bin/env python3
"""
Read-only sandbox check against the configured workbook/sheet.

This script:
- loads `.env` via `leadflow.config.load_settings()`
- instantiates the configured sheet gateway
- runs structural guard against REQUIRED_HEADERS

It intentionally does NOT run orchestration (no writes / no sends).
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow `python scripts/...` without requiring PYTHONPATH tweaks.
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from leadflow.config import google_service_account_info, load_settings  # noqa: E402
from leadflow.constants import REQUIRED_HEADERS  # noqa: E402
from leadflow.sheet_reader import GoogleSheetGateway, MicrosoftSheetGateway  # noqa: E402
from leadflow.structural_guard import StructuralGuard  # noqa: E402


def main() -> int:
    settings = load_settings()

    if settings.platform == "google":
        gateway = GoogleSheetGateway(
            service_account_info=google_service_account_info(settings),
            sheet_id=settings.sheet_id,
        )
    else:
        gateway = MicrosoftSheetGateway(
            tenant_id=settings.ms_tenant_id,
            client_id=settings.ms_client_id,
            client_secret=settings.ms_client_secret,
            site_id=settings.ms_site_id,
            drive_id=settings.ms_drive_id,
            item_id=settings.excel_file_id,
        )

    names = gateway.list_sheet_names()
    print(f"platform={settings.platform}")
    print(f"sheets_found={len(names)}")
    print("sheet_names=" + ", ".join(names))

    guard = StructuralGuard(gateway)
    result = guard.check({k: set(v) for k, v in REQUIRED_HEADERS.items()})
    if not result.ok:
        print(f"STRUCTURAL_GUARD_FAIL reason={result.reason}")
        return 2

    print("STRUCTURAL_GUARD_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
