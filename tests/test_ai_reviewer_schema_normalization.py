import pytest

from backend.app.intelligence.ai.reviewer import validate_review


def valid_payload():
    return {
        "summary": "Synthetic claim review.",
        "key_findings": ["Finding one."],
        "missing_information": [],
        "recommended_actions": ["Routine human review."],
        "human_review_required": False,
    }


def test_single_string_fields_are_normalized():
    data = valid_payload()
    data["key_findings"] = "One finding."
    data["missing_information"] = ""
    data["recommended_actions"] = "Review the claim manually."

    result = validate_review(data)

    assert result["key_findings"] == ["One finding."]
    assert result["missing_information"] == []
    assert result["recommended_actions"] == [
        "Review the claim manually."
    ]
    assert result["human_review_required"] is True


def test_existing_string_lists_are_preserved():
    data = valid_payload()

    result = validate_review(data)

    assert result["key_findings"] == ["Finding one."]
    assert result["recommended_actions"] == [
        "Routine human review."
    ]
    assert result["human_review_required"] is True


def test_non_string_list_items_are_rejected():
    data = valid_payload()
    data["key_findings"] = [{"finding": "Unexpected object"}]

    with pytest.raises(ValueError, match="Invalid field values: key_findings"):
        validate_review(data)


def test_non_string_scalar_is_rejected():
    data = valid_payload()
    data["recommended_actions"] = 123

    with pytest.raises(ValueError, match="Invalid field: recommended_actions"):
        validate_review(data)


def test_missing_schema_field_is_rejected():
    data = valid_payload()
    del data["summary"]

    with pytest.raises(ValueError, match="expected schema"):
        validate_review(data)


def test_human_review_is_always_forced():
    data = valid_payload()
    data["human_review_required"] = False

    result = validate_review(data)

    assert result["human_review_required"] is True
