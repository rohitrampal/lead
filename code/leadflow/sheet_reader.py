from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, Callable

import msal
import requests
from google.oauth2.service_account import Credentials
import gspread

from leadflow.constants import SHEET_NAMES


@dataclass
class SheetTable:
    name: str
    headers: list[str]
    rows: list[dict[str, str]]

    @property
    def col_map(self) -> dict[str, int]:
        return {h: idx for idx, h in enumerate(self.headers)}


class SheetGateway(ABC):
    @abstractmethod
    def list_sheet_names(self) -> list[str]: ...

    @abstractmethod
    def read_table(self, name: str) -> SheetTable: ...

    @abstractmethod
    def append_row(self, name: str, row: dict[str, str]) -> None: ...

    @abstractmethod
    def update_rows(
        self, name: str, predicate: Callable[[dict[str, str]], bool], updates: dict[str, str]
    ) -> int: ...


class InMemorySheetGateway(SheetGateway):
    def __init__(self, tables: Iterable[SheetTable]):
        self.tables = {t.name: t for t in tables}

    def list_sheet_names(self) -> list[str]:
        return list(self.tables.keys())

    def read_table(self, name: str) -> SheetTable:
        return self.tables[name]

    def append_row(self, name: str, row: dict[str, str]) -> None:
        self.tables[name].rows.append(row)

    def update_rows(
        self, name: str, predicate: Callable[[dict[str, str]], bool], updates: dict[str, str]
    ) -> int:
        updated = 0
        table = self.tables[name]
        for row in table.rows:
            if predicate(row):
                row.update(updates)
                updated += 1
        return updated


class GoogleSheetGateway(SheetGateway):
    def __init__(self, service_account_info: dict[str, Any], sheet_id: str):
        creds = Credentials.from_service_account_info(
            service_account_info,
            scopes=[
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive.readonly",
            ],
        )
        self.client = gspread.authorize(creds)
        self.workbook = self.client.open_by_key(sheet_id)

    def list_sheet_names(self) -> list[str]:
        return [ws.title for ws in self.workbook.worksheets()]

    def read_table(self, name: str) -> SheetTable:
        ws = self.workbook.worksheet(name)
        values = ws.get_all_values()
        if not values:
            return SheetTable(name=name, headers=[], rows=[])
        headers = values[0]
        rows: list[dict[str, str]] = []
        for raw in values[1:]:
            padded = raw + [""] * (len(headers) - len(raw))
            rows.append({h: padded[idx] for idx, h in enumerate(headers)})
        return SheetTable(name=name, headers=headers, rows=rows)

    def append_row(self, name: str, row: dict[str, str]) -> None:
        ws = self.workbook.worksheet(name)
        headers = ws.row_values(1)
        ordered = [row.get(header, "") for header in headers]
        ws.append_row(ordered, value_input_option="USER_ENTERED")

    def update_rows(
        self, name: str, predicate: Callable[[dict[str, str]], bool], updates: dict[str, str]
    ) -> int:
        ws = self.workbook.worksheet(name)
        table = self.read_table(name)
        updated = 0
        for idx, row in enumerate(table.rows, start=2):
            if not predicate(row):
                continue
            for key, value in updates.items():
                if key not in table.col_map:
                    continue
                col_idx = table.col_map[key] + 1
                ws.update_cell(idx, col_idx, value)
            updated += 1
        return updated


class MicrosoftSheetGateway(SheetGateway):
    def __init__(
        self,
        tenant_id: str,
        client_id: str,
        client_secret: str,
        site_id: str,
        drive_id: str,
        item_id: str,
    ):
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.site_id = site_id
        self.drive_id = drive_id
        self.item_id = item_id
        self._token = self._get_token()
        self.base = (
            f"https://graph.microsoft.com/v1.0/sites/{self.site_id}/drives/"
            f"{self.drive_id}/items/{self.item_id}/workbook"
        )

    def _get_token(self) -> str:
        authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        app = msal.ConfidentialClientApplication(
            self.client_id, authority=authority, client_credential=self.client_secret
        )
        result = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
        token = result.get("access_token")
        if not token:
            raise ValueError("Unable to acquire Microsoft Graph token")
        return token

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json"}

    def _request(self, method: str, url: str, payload: dict | None = None) -> dict:
        response = requests.request(method, url, headers=self._headers(), json=payload, timeout=30)
        response.raise_for_status()
        if not response.content:
            return {}
        return response.json()

    def list_sheet_names(self) -> list[str]:
        url = f"{self.base}/worksheets"
        payload = self._request("GET", url)
        return [ws["name"] for ws in payload.get("value", [])]

    def read_table(self, name: str) -> SheetTable:
        used_range = f"{self.base}/worksheets/{name}/usedRange(valuesOnly=true)"
        payload = self._request("GET", used_range)
        values = payload.get("values", [])
        if not values:
            return SheetTable(name=name, headers=[], rows=[])
        headers = [str(h) for h in values[0]]
        rows: list[dict[str, str]] = []
        for raw in values[1:]:
            padded = [str(v) if v is not None else "" for v in raw] + [""] * (len(headers) - len(raw))
            rows.append({h: padded[idx] for idx, h in enumerate(headers)})
        return SheetTable(name=name, headers=headers, rows=rows)

    def append_row(self, name: str, row: dict[str, str]) -> None:
        table = self.read_table(name)
        headers = table.headers
        ordered = [row.get(header, "") for header in headers]
        next_row = len(table.rows) + 2
        end_col_letter = _column_letter(len(headers))
        address = f"A{next_row}:{end_col_letter}{next_row}"
        url = f"{self.base}/worksheets/{name}/range(address='{address}')"
        self._request("PATCH", url, {"values": [ordered]})

    def update_rows(
        self, name: str, predicate: Callable[[dict[str, str]], bool], updates: dict[str, str]
    ) -> int:
        table = self.read_table(name)
        updated = 0
        for row_idx, row in enumerate(table.rows, start=2):
            if not predicate(row):
                continue
            for col_name, new_value in updates.items():
                if col_name not in table.col_map:
                    continue
                col_letter = _column_letter(table.col_map[col_name] + 1)
                address = f"{col_letter}{row_idx}:{col_letter}{row_idx}"
                url = f"{self.base}/worksheets/{name}/range(address='{address}')"
                self._request("PATCH", url, {"values": [[new_value]]})
            updated += 1
        return updated


def required_sheet_set() -> set[str]:
    return set(SHEET_NAMES)


def _column_letter(column_number: int) -> str:
    letters = []
    n = column_number
    while n > 0:
        n, rem = divmod(n - 1, 26)
        letters.append(chr(65 + rem))
    return "".join(reversed(letters))

