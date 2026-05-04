from __future__ import annotations

from dataclasses import dataclass

from leadflow.sheet_reader import SheetGateway, required_sheet_set


@dataclass
class StructuralGuardResult:
    ok: bool
    reason: str = ""


class StructuralGuard:
    def __init__(self, gateway: SheetGateway):
        self.gateway = gateway

    def check(self, required_headers: dict[str, set[str]]) -> StructuralGuardResult:
        existing_list = self.gateway.list_sheet_names()
        if len(existing_list) != len(set(existing_list)):
            return StructuralGuardResult(False, "duplicate sheet detected")
        existing = set(existing_list)
        required = required_sheet_set()
        if existing != required:
            return StructuralGuardResult(False, "sheet set mismatch")

        for sheet_name, required_header_set in required_headers.items():
            table = self.gateway.read_table(sheet_name)
            present = set(table.headers)
            if not required_header_set.issubset(present):
                return StructuralGuardResult(False, f"missing headers in {sheet_name}")
        return StructuralGuardResult(True)

