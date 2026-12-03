from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.database.connection import get_user_db
from backend.app.core.security import get_current_user
from backend.app.models.claim import Claim

from backend.app.intelligence.ai.reviewer import review_claim
from backend.app.intelligence.risk.engine import assess_claim
from backend.app.intelligence.semantic.engine import find_similar_claims

from backend.app.intelligence.deep_learning.inference import (
    get_model_status,
    predict_claim
)


router = APIRouter(
    prefix="/api/ai",
    tags=["AI Intelligence"]
)


def claim_to_dict(claim):

    return {
        "id": claim.id,
        "claim_number": claim.claim_number,
        "claimant_name": claim.claimant_name,
        "insurance_type": claim.insurance_type,
        "policy_number": claim.policy_number,
        "incident_date": claim.incident_date,
        "claimed_amount": claim.claimed_amount,
        "description": claim.description,
        "motor_details": claim.motor_details
    }


@router.get("/status")
def ai_status():

    return {
        "success": True,

        "llm_provider": "Groq",
        "llm_configured": bool(settings.GROQ_API_KEY),
        "llm_model": settings.GROQ_MODEL,

        "embedding_model": (
            "sentence-transformers/all-MiniLM-L6-v2"
        ),

        "semantic_engine": "configured_lazy_load",
        "rule_based_risk_engine": "available",

        "fraud_prediction_model": get_model_status()
    }


@router.post("/claims/{claim_id}/model-assessment")
def structured_model_assessment(
    claim_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db)
):

    claim = (
        db.query(Claim)
        .filter(
            Claim.id == claim_id,
            Claim.owner_id == current_user.id,
        )
        .first()
    )

    if claim is None:
        raise HTTPException(
            status_code=404,
            detail="Claim not found."
        )

    result = predict_claim(
        claim.insurance_type,
        claim.motor_details
    )

    return {
        "success": True,
        "claim_id": claim.id,
        "claim_number": claim.claim_number,
        "structured_model_analysis": result,
        "human_review_required": True
    }


@router.post("/claims/{claim_id}/review")
def ai_claim_review(
    claim_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db)
):

    claim = (
        db.query(Claim)
        .filter(
            Claim.id == claim_id,
            Claim.owner_id == current_user.id,
        )
        .first()
    )

    if claim is None:
        raise HTTPException(
            status_code=404,
            detail="Claim not found."
        )

    if not settings.GROQ_API_KEY:

        raise HTTPException(
            status_code=503,
            detail="AI provider is not configured."
        )

    claim_data = claim_to_dict(claim)

    risk_assessment = assess_claim(
        claim_data,
        db=db,
        exclude_claim_id=claim.id,
        owner_id=current_user.id,
    )

    candidates = (
        db.query(Claim)
        .filter(
            Claim.id != claim.id,
            Claim.owner_id == current_user.id,
            func.lower(Claim.insurance_type)
            == str(claim.insurance_type or "").strip().lower(),
        )
        .order_by(Claim.id.desc())
        .limit(200)
        .all()
    )

    similar_claims = []
    semantic_status = "unavailable"
    semantic_error = None

    try:
        similar_claims = find_similar_claims(
            source_claim=claim,
            candidate_claims=candidates,
            top_k=5
        )
        semantic_status = "completed"
    except Exception as error:
        semantic_error = type(error).__name__

    structured_model_analysis = None
    structured_model_status = "unavailable"
    structured_model_error = None

    try:
        structured_model_analysis = predict_claim(
            claim.insurance_type,
            claim.motor_details
        )
        structured_model_status = "completed"
    except Exception as error:
        structured_model_error = type(error).__name__

    try:
        ai_result = review_claim(
            claim=claim_data,
            risk_assessment=risk_assessment,
            similar_claims=similar_claims,
            structured_model_analysis=structured_model_analysis,
            investigation_context={
                "semantic_analysis": {
                    "status": semantic_status,
                    "error": semantic_error,
                },
                "structured_model_analysis": {
                    "status": structured_model_status,
                    "error": structured_model_error,
                },
            },
        )

    except RuntimeError as error:

        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error

    except Exception as error:

        raise HTTPException(
            status_code=503,
            detail=(
                "AI analysis unavailable: "
                + type(error).__name__
            )
        ) from error

    return {
        "success": True,

        "claim_id": claim.id,
        "claim_number": claim.claim_number,

        "rule_based_assessment": risk_assessment,

        "semantic_analysis": {
            "status": semantic_status,
            "matches_found": len(similar_claims) if semantic_status == "completed" else None,
            "matches": similar_claims if semantic_status == "completed" else None,
            "unavailable_reason": semantic_error,
            "is_fraud_probability": False
        },

        "structured_model_analysis": structured_model_analysis,
        "structured_model_status": structured_model_status,
        "structured_model_unavailable_reason": structured_model_error,

        "ai_review": ai_result,

        "human_review_required": True
    }
