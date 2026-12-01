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

def test_wrapped_json_response_is_recovered(monkeypatch):
    import json
    from types import SimpleNamespace

    from backend.app.intelligence.ai import reviewer

    monkeypatch.setattr(
        reviewer.settings,
        "GROQ_API_KEY",
        "test-key"
    )

    payload = {
        "summary": "Claim requires document verification.",
        "key_findings": ["Claim description is available."],
        "missing_information": ["Supporting invoice."],
        "recommended_actions": ["Verify the invoice."],
        "human_review_required": False,
    }

    response_content = (
        "Here is the requested review:\n"
        + json.dumps(payload)
        + "\nEnd of review."
    )

    response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=response_content)
            )
        ]
    )

    fake_client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(
                create=lambda **kwargs: response
            )
        )
    )

    monkeypatch.setattr(
        reviewer,
        "Groq",
        lambda **kwargs: fake_client
    )

    result = reviewer.review_claim(
        claim={
            "insurance_type": "health",
            "description": "Synthetic test claim.",
            "claimed_amount": 25000,
        },
        risk_assessment={
            "risk_score": 10,
            "risk_level": "low",
            "risk_reasons": [],
            "recommendation": "Continue normal verification.",
        },
        similar_claims=[],
    )

    assert result["provider"] == "Groq"
    assert result["risk_score_modified"] is False
    assert result["is_fraud_probability"] is False
    assert result["analysis"]["human_review_required"] is True
