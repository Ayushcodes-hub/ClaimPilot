from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.database.connection import get_db
from backend.app.models.claim import Claim
from backend.app.intelligence.ai.reviewer import review_claim
from backend.app.intelligence.risk.engine import assess_claim
from backend.app.intelligence.semantic.engine import find_similar_claims


router = APIRouter(prefix="/api/ai", tags=["AI Intelligence"])


@router.get("/status")
def ai_status():
    return {
        "success": True,
        "llm_provider": "Groq",
        "llm_configured": bool(settings.GROQ_API_KEY),
        "llm_model": settings.GROQ_MODEL,
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "semantic_engine": "configured_lazy_load",
        "rule_based_risk_engine": "available",
        "fraud_prediction_model": "not_trained",
    }


@router.post("/claims/{claim_id}/review")
def ai_claim_review(
    claim_id: int,
    db: Session = Depends(get_db),
):
    claim = db.query(Claim).filter(Claim.id == claim_id).first()

    if claim is None:
        raise HTTPException(
            status_code=404,
            detail="Claim not found.",
        )

    if not settings.GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="AI provider is not configured. Set GROQ_API_KEY locally.",
        )

    claim_data = {
        "claim_number": claim.claim_number,
        "claimant_name": claim.claimant_name,
        "insurance_type": claim.insurance_type,
        "policy_number": claim.policy_number,
        "incident_date": claim.incident_date,
        "claimed_amount": claim.claimed_amount,
        "description": claim.description,
    }

    risk_assessment = assess_claim(
        claim_data,
        db=db,
        exclude_claim_id=claim.id,
    )

    candidates = (
        db.query(Claim)
        .filter(Claim.id != claim.id)
        .order_by(Claim.id.desc())
        .limit(200)
        .all()
    )

    try:
        similar_claims = find_similar_claims(
            source_claim=claim,
            candidate_claims=candidates,
            top_k=5,
        )

        ai_result = review_claim(
            claim=claim_data,
            risk_assessment=risk_assessment,
            similar_claims=similar_claims,
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"AI analysis unavailable: {type(error).__name__}",
        ) from error

    return {
        "success": True,
        "claim_id": claim.id,
        "claim_number": claim.claim_number,
        "rule_based_assessment": risk_assessment,
        "semantic_analysis": {
            "matches_found": len(similar_claims),
            "matches": similar_claims,
            "is_fraud_probability": False,
        },
        "ai_review": ai_result,
        "human_review_required": True,
    }