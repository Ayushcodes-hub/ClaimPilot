import numpy as np

from backend.app.intelligence.classification import classifier


class FakeModel:
    def encode(self, texts, **kwargs):
        # Identical vectors: category evidence must determine the result.
        return np.tile(
            np.array([[1.0, 0.0, 0.0, 0.0]], dtype=float),
            (len(texts), 1),
        )


def test_short_text_requires_review():
    result = classifier.classify_document_text("Very short text")
    assert result["category"] is None
    assert result["classification_status"] == "insufficient_text"


def test_medical_document_routes_to_health(monkeypatch):
    monkeypatch.setattr(classifier, "get_model", lambda: FakeModel())

    result = classifier.classify_document_text(
        "Hospital medical treatment diagnosis and surgery "
        "with patient discharge summary and health insurance claim."
    )

    assert result["category"] == "health"
    assert "hospital" in result["category_evidence"]
    assert result["requires_human_review"] is True


def test_motor_document_routes_to_motor(monkeypatch):
    monkeypatch.setattr(classifier, "get_model", lambda: FakeModel())

    result = classifier.classify_document_text(
        "Motor vehicle repair estimate and garage invoice "
        "for automobile damage and registration certificate."
    )

    assert result["category"] == "motor"


def test_ambiguous_document_is_not_forced(monkeypatch):
    monkeypatch.setattr(classifier, "get_model", lambda: FakeModel())

    result = classifier.classify_document_text(
        "Hospital medical treatment and vehicle motor repair "
        "for a patient involved in an incident."
    )

    assert result["category"] is None
    assert result["classification_status"] == "ambiguous"


def test_unrelated_document_is_not_forced(monkeypatch):
    monkeypatch.setattr(classifier, "get_model", lambda: FakeModel())

    result = classifier.classify_document_text(
        "This is a general administrative letter containing "
        "information about an unrelated office meeting."
    )

    assert result["category"] is None
    assert result["classification_status"] == "insufficient_category_evidence"
