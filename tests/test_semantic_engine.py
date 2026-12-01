from dataclasses import dataclass

from backend.app.intelligence.semantic import engine


@dataclass
class FakeClaim:
    id: int
    claim_number: str
    insurance_type: str
    description: str
    claimed_amount: float
    status: str


def test_claim_text_uses_type_and_description():
    claim = FakeClaim(
        1, "CP-001", "health", "Hospital treatment after accident.", 85000, "submitted"
    )

    result = engine.claim_text(claim)

    assert "health" in result
    assert "Hospital treatment after accident." in result


def test_empty_candidates_return_empty_list():
    claim = FakeClaim(
        1, "CP-001", "health", "Hospital treatment.", 85000, "submitted"
    )

    assert engine.find_similar_claims(claim, []) == []


def test_similar_claims_are_ranked(monkeypatch):
    source = FakeClaim(
        1, "CP-001", "health", "Hospital treatment after accident.", 85000, "submitted"
    )
    candidates = [
        FakeClaim(2, "CP-002", "health", "Similar medical treatment.", 85000, "submitted"),
        FakeClaim(3, "CP-003", "motor", "Vehicle damage after storm.", 120000, "submitted"),
    ]

    monkeypatch.setattr(
        engine,
        "compare_claim_texts",
        lambda source_text, candidate_texts: [0.92, 0.21],
    )

    results = engine.find_similar_claims(source, candidates, top_k=5)

    assert len(results) == 2
    assert results[0]["claim_id"] == 2
    assert results[0]["similarity_score"] == 0.92
    assert results[1]["claim_id"] == 3


def test_top_k_is_limited(monkeypatch):
    source = FakeClaim(
        1, "CP-001", "health", "Hospital treatment.", 85000, "submitted"
    )
    candidates = [
        FakeClaim(i, f"CP-{i:03}", "health", f"Claim description {i}", 10000, "submitted")
        for i in range(2, 7)
    ]

    monkeypatch.setattr(
        engine,
        "compare_claim_texts",
        lambda source_text, candidate_texts: [0.8] * len(candidate_texts),
    )

    results = engine.find_similar_claims(source, candidates, top_k=2)

    assert len(results) == 2
