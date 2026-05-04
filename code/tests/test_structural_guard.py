from leadflow.sheet_reader import InMemorySheetGateway, SheetTable
from leadflow.structural_guard import StructuralGuard


def test_structural_guard_detects_missing_header() -> None:
    tables = [
        SheetTable("Schema", ["A"], []),
        SheetTable("Lead Intake", ["Name"], []),
        SheetTable("Campaign Engine", ["Lead ID"], []),
        SheetTable("Templates", ["Template ID"], []),
        SheetTable("System Control", ["Config Key"], []),
        SheetTable("Archive", ["Lead ID"], []),
        SheetTable("Dashboard", ["Metric"], []),
    ]
    guard = StructuralGuard(InMemorySheetGateway(tables))
    result = guard.check({"Lead Intake": {"Name", "Email"}})
    assert not result.ok

