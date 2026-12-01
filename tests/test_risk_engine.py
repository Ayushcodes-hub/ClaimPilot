from datetime import date

from backend.app.intelligence.risk.engine import _parse_date


def test_date_formats_normalize_to_same_date():
    assert _parse_date("15/11/2026") == date(2026, 11, 15)
    assert _parse_date("2026-11-15") == date(2026, 11, 15)
    assert _parse_date("15-11-2026") == date(2026, 11, 15)


def test_invalid_date_returns_none():
    assert _parse_date("not-a-date") is None

def test_datetime_is_normalized_to_date():
    from datetime import datetime

    value = datetime(2026, 11, 15, 14, 30)

    assert _parse_date(value) == date(2026, 11, 15)


def test_future_datetime_does_not_raise_type_error():
    from datetime import datetime
    from backend.app.intelligence.risk.engine import assess_claim

    assessment = assess_claim({
        "claimant_name": "Synthetic Claimant",
        "insurance_type": "health",
        "policy_number": "TEST-POLICY-001",
        "incident_date": datetime(2099, 1, 1, 12, 0),
        "claimed_amount": 25000,
        "description": "Synthetic claim for regression testing.",
    })

    assert "future_incident_date" in assessment["flags"]
    assert assessment["is_fraud_probability"] is False
