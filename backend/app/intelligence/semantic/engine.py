
import os
import threading
from typing import Any

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = os.getenv(
    "CLAIMPILOT_EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2",
)

_model = None
_model_lock = threading.Lock()


def get_model() -> SentenceTransformer:
    """Load the embedding model once, safely, on CPU."""
    global _model

    if _model is None:
        with _model_lock:
            if _model is None:
                _model = SentenceTransformer(MODEL_NAME, device="cpu")

    return _model


def claim_text(claim: Any) -> str:
    """Build a privacy-conscious semantic representation of a claim."""
    insurance_type = str(
        getattr(claim, "insurance_type", "") or ""
    ).strip()

    description = str(
        getattr(claim, "description", "") or ""
    ).strip()

    return (
        f"Insurance type: {insurance_type}. "
        f"Claim description: {description}"
    ).strip()


def compare_claim_texts(
    source_text: str,
    candidate_texts: list[str],
) -> list[float]:
    """Return cosine similarities between one source and candidate texts."""
    if not candidate_texts:
        return []

    if not source_text.strip():
        raise ValueError("Source claim has no usable text.")

    if any(not text.strip() for text in candidate_texts):
        raise ValueError("A candidate claim has no usable text.")

    model = get_model()

    texts = [source_text] + candidate_texts

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    source_embedding = embeddings[0]
    candidate_embeddings = embeddings[1:]

    scores = np.dot(candidate_embeddings, source_embedding)

    return [
        float(np.clip(score, -1.0, 1.0))
        for score in scores
    ]


def find_similar_claims(
    source_claim: Any,
    candidate_claims: list[Any],
    top_k: int = 5,
) -> list[dict]:
    """
    Rank claims by semantic similarity within the same insurance domain.
    Cross-insurance comparisons are excluded.
    """

    source_type = str(
        getattr(source_claim, "insurance_type", "") or ""
    ).strip().casefold()

    if not source_type:
        return []

    source_text = claim_text(source_claim)

    if not source_text.strip():
        return []

    # Only compare claims belonging to the same insurance category.
    usable_claims = [
        claim
        for claim in candidate_claims
        if (
            str(
                getattr(claim, "insurance_type", "") or ""
            ).strip().casefold() == source_type
            and claim_text(claim).strip()
        )
    ]

    if not usable_claims:
        return []

    candidate_texts = [
        claim_text(claim)
        for claim in usable_claims
    ]

    scores = compare_claim_texts(
        source_text,
        candidate_texts
    )

    results = []

    for claim, score in zip(usable_claims, scores):
        results.append({
            "claim_id": claim.id,
            "claim_number": claim.claim_number,
            "insurance_type": claim.insurance_type,
            "similarity_score": round(score, 4),
            "claimed_amount": float(
                claim.claimed_amount or 0
            ),
            "status": claim.status,
        })

    results.sort(
        key=lambda item: item["similarity_score"],
        reverse=True,
    )

    return results[:max(1, min(top_k, 20))]
