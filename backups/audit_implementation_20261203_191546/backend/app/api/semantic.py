from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.database.connection import get_user_db
from backend.app.core.security import get_current_user
from backend.app.models.claim import Claim
from backend.app.intelligence.semantic.engine import find_similar_claims


router = APIRouter(prefix="/api/semantic", tags=["Semantic Intelligence"])


@router.get("/claims/{claim_id}/similarity")
def analyze_claim_similarity(
    claim_id: int,
    top_k: int = Query(default=5, ge=1, le=20),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    """Find semantically similar claims using a pretrained text encoder."""

    source_claim = (
        db.query(Claim)
        .filter(
            Claim.id == claim_id,
            Claim.owner_id == current_user.id,
        )
        .first()
    )

    if source_claim is None:
        raise HTTPException(status_code=404, detail="Claim not found.")

    candidates = (
        db.query(Claim)
        .filter(
            Claim.id != claim_id,
            Claim.owner_id == current_user.id,
        )
        .all()
    )

    try:
        matches = find_similar_claims(
            source_claim=source_claim,
            candidate_claims=candidates,
            top_k=top_k,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Semantic model unavailable: {type(exc).__name__}",
        )

    return {
        "success": True,
        "claim_id": source_claim.id,
        "claim_number": source_claim.claim_number,
        "model": "all-MiniLM-L6-v2",
        "model_device": "cpu",
        "assessment_type": "semantic_similarity",
        "matches_found": len(matches),
        "matches": matches,
        "is_fraud_probability": False,
        "risk_score_modified": False,
        "explanation": (
            "Similarity measures textual meaning, not fraud probability. "
            "Results are investigative evidence and require human review."
        ),
    }
