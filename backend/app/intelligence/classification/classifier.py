"""Conservative insurance document classification.

Combines semantic similarity with explicit category-specific text evidence.
All scores are uncalibrated routing scores, never fraud probabilities.
"""

import re
from typing import Any

import numpy as np

from backend.app.intelligence.semantic.engine import get_model, MODEL_NAME


CATEGORY_PROTOTYPES = {
    "health": [
        "Health insurance claim for hospitalization, medical treatment, diagnosis, surgery and hospital expenses.",
        "Medical reimbursement with prescriptions, doctor reports, patient records and discharge summaries.",
    ],
    "motor": [
        "Motor insurance claim for car or motorcycle accident, vehicle damage and garage repair bills.",
        "Vehicle registration, automobile repair estimate, driving licence and motor insurance claim.",
    ],
    "property": [
        "Property insurance claim for damage to a house, building, commercial premises or household contents.",
        "Fire, flood, burglary and structural damage insurance assessment and repair expenses.",
    ],
    "travel": [
        "Travel insurance claim for flight cancellation, lost baggage, trip interruption and overseas emergencies.",
        "Airline tickets, boarding passes, travel itinerary and international travel insurance.",
    ],
    "life": [
        "Life insurance claim for death benefits, nominee settlement and beneficiary documentation.",
        "Death certificate, policyholder details and life assured beneficiary claim.",
    ],
    "other": [
        "General insurance correspondence and administrative documents outside the supported insurance categories.",
        "Uncategorized financial or insurance paperwork.",
    ],
}

CATEGORY_TERMS = {
    "health": [
        "hospital", "hospitalization", "medical", "treatment", "diagnosis",
        "surgery", "prescription", "doctor", "patient", "discharge summary",
        "medicine", "clinic", "ambulance", "health insurance",
    ],
    "motor": [
        "vehicle", "motor", "car", "motorcycle", "automobile",
        "registration certificate", "driving licence", "garage",
        "repair estimate", "chassis", "engine damage",
    ],
    "property": [
        "property", "building", "house", "premises", "fire damage",
        "flood damage", "burglary", "structural damage", "household contents",
    ],
    "travel": [
        "travel insurance", "flight", "airline", "baggage",
        "boarding pass", "passport", "itinerary", "trip cancellation",
        "flight cancellation", "overseas",
    ],
    "life": [
        "life insurance", "death certificate", "deceased",
        "nominee", "beneficiary", "death benefit", "life assured",
    ],
    "other": [],
}


def _matches(text: str, terms: list[str]) -> list[str]:
    found = []
    for term in terms:
        pattern = r"(?<!\w)" + re.escape(term) + r"(?!\w)"
        if re.search(pattern, text, flags=re.IGNORECASE):
            found.append(term)
    return found


def classify_document_text(text: str) -> dict[str, Any]:
    """Return a conservative category suggestion with supporting evidence."""

    cleaned = " ".join(str(text or "").split())

    if len(cleaned) < 30:
        return {
            "category": None,
            "similarity_score": None,
            "routing_score": None,
            "alternatives": [],
            "category_evidence": [],
            "classification_status": "insufficient_text",
            "requires_human_review": True,
            "model": MODEL_NAME,
            "score_type": "uncalibrated_routing_score",
        }

    cleaned = cleaned[:12000]
    categories = list(CATEGORY_PROTOTYPES)
    prototypes = [
        item
        for category in categories
        for item in CATEGORY_PROTOTYPES[category]
    ]

    model = get_model()
    embeddings = model.encode(
        [cleaned] + prototypes,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    document_vector = embeddings[0]
    ranked = []

    offset = 1
    for category in categories:
        prototype_vectors = embeddings[offset:offset + 2]
        offset += 2

        prototype_vector = prototype_vectors.mean(axis=0)
        norm = np.linalg.norm(prototype_vector)

        if norm:
            prototype_vector /= norm

        similarity = float(np.clip(
            np.dot(document_vector, prototype_vector), -1, 1
        ))

        evidence = _matches(cleaned, CATEGORY_TERMS[category])
        lexical_score = min(len(evidence) / 3.0, 1.0)

        # A routing aid, not a probability or calibrated confidence.
        routing_score = (
            0.35 * ((similarity + 1.0) / 2.0)
            + 0.65 * lexical_score
        )

        ranked.append({
            "category": category,
            "similarity_score": round(similarity, 4),
            "routing_score": round(routing_score, 4),
            "evidence": evidence,
        })

    ranked.sort(key=lambda item: item["routing_score"], reverse=True)

    evidence_ranked = sorted(
        ranked,
        key=lambda item: len(item["evidence"]),
        reverse=True,
    )

    best = ranked[0]
    second = ranked[1]

    best_evidence_count = len(best["evidence"])
    second_evidence_count = len(second["evidence"])

    # Reject documents containing meaningful evidence for multiple
    # insurance categories instead of forcing a potentially wrong label.
    competing_categories = [
        item for item in ranked
        if len(item["evidence"]) > 0
    ]

    if best_evidence_count == 0:
        selected_category = None
        status = "insufficient_category_evidence"
    elif len(competing_categories) > 1:
        selected_category = None
        status = "ambiguous"
    else:
        selected_category = best["category"]
        status = "completed"
    return {
        "category": selected_category,
        "similarity_score": (
            best["similarity_score"] if selected_category else None
        ),
        "routing_score": (
            best["routing_score"] if selected_category else None
        ),
        "alternatives": [
            {
                "category": item["category"],
                "similarity_score": item["similarity_score"],
                "routing_score": item["routing_score"],
            }
            for item in ranked
            if item["category"] != selected_category
        ][:3],
        "category_evidence": (
            best["evidence"] if selected_category else []
        ),
        "classification_status": status,
        "requires_human_review": True,
        "model": MODEL_NAME,
        "score_type": "uncalibrated_routing_score",
    }
