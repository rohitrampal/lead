from leadflow.data_layer import DataRepository
from leadflow.validation_engine import validate_lead


def test_invalid_phone_is_rejected() -> None:
    repo = DataRepository()
    result = validate_lead(repo, "C1", "user@example.com", "123")
    assert not result.accepted
    assert "Invalid phone format" in result.notes


def test_duplicate_is_rejected() -> None:
    repo = DataRepository()
    lead_ref = validate_lead(repo, "C1", "user@example.com", "9876543210").lead_ref
    assert lead_ref
    repo.upsert_lead("C1", lead_ref, {"sequence_state": "NEW"})
    duplicate = validate_lead(repo, "C1", "user@example.com", "9876543210")
    assert "Duplicate" in duplicate.notes

