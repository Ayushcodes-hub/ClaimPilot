from datetime import date

from backend.app.intelligence.risk.engine import _parse_date


def test_date_formats_normalize_to_same_date():
    assert _parse_date("15/11/2026") == date(2026, 11, 15)
    assert _parse_date("2026-11-15") == date(2026, 11, 15)
    assert _parse_date("15-11-2026") == date(2026, 11, 15)


def test_invalid_date_returns_none():
    assert _parse_date("not-a-date") is None
