from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.connection import get_user_db
from backend.app.models.claim import Claim
from backend.app.models.document import Document
from backend.app.agents.claim_investigation import run_investigation
from backend.app.intelligence.deep_learning.inference import get_model_status
from backend.app.core.config import settings


router = APIRouter(
    prefix="/api/agentic",
    tags=["Agentic AI Investigation"],
)


@router.get("/status")
def agentic_status():
    return {
        "success": True,
        "system": "ClaimPilot Agentic Investigation",
        "scope": "motor_insurance_only",
        "agents": [
            "Intake Agent",
            "Planning Agent",
            "Risk Agent",
            "DL Agent",
            "Similarity Agent",
            "Document Agent",
            "Evidence Agent",
            "Groq Investigation Agent",
        ],
        "planner": "groq_dynamic_bounded_replanning_with_fallback",
        "groq_configured": bool(settings.GROQ_API_KEY),
        "dl_model": get_model_status(),
        "human_decision_required": True,
    }


@router.post("/claims/{claim_id}/investigate")
def investigate_motor_claim(
    claim_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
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
            detail="Claim not found.",
        )

    if str(claim.insurance_type or "").strip().lower() != "motor":
        raise HTTPException(
            status_code=422,
            detail=(
                "The ClaimPilot Agentic Investigation pilot "
                "currently supports motor insurance claims only."
            ),
        )

    candidates = (
        db.query(Claim)
        .filter(
            Claim.id != claim.id,
            Claim.owner_id == current_user.id,
            func.lower(Claim.insurance_type) == "motor",
        )
        .order_by(Claim.id.desc())
        .limit(200)
        .all()
    )

    documents = (
        db.query(Document)
        .filter(
            Document.claim_id == claim.id,
            Document.owner_id == current_user.id,
        )
        .order_by(Document.created_at.desc())
        .limit(100)
        .all()
    )

    claim_data = {
        "id": claim.id,
        "claim_number": claim.claim_number,
        "claimant_name": claim.claimant_name,
        "insurance_type": claim.insurance_type,
        "policy_number": claim.policy_number,
        "incident_date": claim.incident_date,
        "claimed_amount": claim.claimed_amount,
        "description": claim.description,
        "motor_details": claim.motor_details,
    }

    try:
        return run_investigation(
            claim=claim,
            claim_data=claim_data,
            candidates=candidates,
            documents=documents,
            db=db,
            owner_id=current_user.id,
        )
    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=(
                "Agentic investigation could not be completed: "
                + type(error).__name__
            ),
        ) from error