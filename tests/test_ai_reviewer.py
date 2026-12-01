from backend.app.intelligence.ai.reviewer import validate_review


def valid_payload():
    return {
        "summary": "Claim requires document verification.",
        "key_findings": ["Claim description is available."],
        "missing_information": ["Supporting invoice."],
        "recommended_actions": ["Verify the invoice."],
        "human_review_required": True,
    }


def test_valid_ai_review_is_accepted():
    result = validate_review(valid_payload())
    assert result["human_review_required"] is True


def test_invalid_ai_review_is_rejected():
    payload = valid_payload()
    payload["human_review_required"] = "yes"

    try:
        validate_review(payload)
        assert False, "Invalid response should be rejected."
    except ValueError:
        pass


def test_extra_ai_fields_are_rejected():
    payload = valid_payload()
    payload["fraud_probability"] = 0.99

    try:
        validate_review(payload)
        assert False, "Unexpected fields should be rejected."
    except ValueError:
        pass