from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from backend.app.database.connection import get_user_db
from backend.app.core.security import get_current_user
from backend.app.models.claim import Claim

from backend.app.schemas.claim import ClaimCreate, ClaimResponse
from backend.app.schemas.motor_claim import MotorClaimFeatures

from backend.app.intelligence.risk.engine import assess_claim


router = APIRouter(
    prefix="/api/claims",
    tags=["Claims"],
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
        "motor_details": claim.motor_details,
    }


@router.post("/", response_model=ClaimResponse)
def create_claim(
    payload: ClaimCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    if (
        payload.insurance_type == "health"
        and payload.motor_details is not None
    ):
        raise HTTPException(
            422,
            "Motor details cannot be attached to a health claim.",
        )

    motor_details = (
        payload.motor_details.model_dump()
        if payload.motor_details is not None
        else None
    )

    claim_data = {
        "claim_number": "CP-" + uuid4().hex[:10].upper(),
        "claimant_name": payload.claimant_name.strip(),
        "insurance_type": payload.insurance_type,
        "policy_number": (
            payload.policy_number.strip()
            if payload.policy_number else None
        ),
        "incident_date": payload.incident_date,
        "claimed_amount": payload.claimed_amount,
        "description": payload.description,
        "motor_details": motor_details,
    }

    try:
        assessment = assess_claim(
            claim_data, db=db, owner_id=current_user.id
        )

        claim = Claim(
            **claim_data,
            owner_id=current_user.id,
            status=(
                "pending_review"
                if assessment["review_required"]
                else "submitted"
            ),
            risk_score=assessment["risk_score"],
            risk_level=assessment["risk_level"],
            risk_reasons=assessment["risk_reasons"],
        )

        db.add(claim)
        db.commit()
        db.refresh(claim)
        return claim

    except Exception:
        db.rollback()
        raise


@router.put("/{claim_id}/motor-details")
def update_motor_details(
    claim_id: int,
    payload: MotorClaimFeatures,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    claim = db.query(Claim).filter(
        Claim.id == claim_id,
        Claim.owner_id == current_user.id,
    ).first()

    if claim is None:
        raise HTTPException(404, "Claim not found.")

    if claim.insurance_type.lower() != "motor":
        raise HTTPException(
            422,
            "Motor details are only valid for motor claims.",
        )

    try:
        claim.motor_details = payload.model_dump()
        db.commit()
        db.refresh(claim)

        return {
            "success": True,
            "claim_id": claim.id,
            "claim_number": claim.claim_number,
            "motor_details_saved": True,
            "message": "Motor details saved. Run model assessment next.",
        }

    except Exception:
        db.rollback()
        raise


@router.get("/", response_model=list[ClaimResponse])
def list_claims(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    insurance_type: str | None = None,
    status: str | None = None,
    risk_level: str | None = None,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    query = db.query(Claim).filter(
        Claim.owner_id == current_user.id
    )

    if insurance_type:
        insurance_type = insurance_type.strip().lower()
        if insurance_type not in {"health", "motor"}:
            raise HTTPException(
                422,
                "insurance_type must be health or motor.",
            )
        query = query.filter(
            Claim.insurance_type.ilike(insurance_type)
        )

    if status:
        query = query.filter(Claim.status == status.strip())

    if risk_level:
        allowed_levels = {"low", "medium", "high", "critical", "unassessed"}
        risk_level = risk_level.strip().lower()

        if risk_level not in allowed_levels:
            raise HTTPException(422, "Invalid risk_level filter.")

        query = query.filter(Claim.risk_level == risk_level)

    total = query.count()
    items = (
        query
        .order_by(Claim.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


    return items


@router.get("/{claim_id}")
def get_claim(
    claim_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    claim = db.query(Claim).filter(
        Claim.id == claim_id,
        Claim.owner_id == current_user.id,
    ).first()

    if claim is None:
        raise HTTPException(404, "Claim not found.")

    result = claim_to_dict(claim)
    result.update({
        "status": claim.status,
        "risk_score": claim.risk_score,
        "risk_level": claim.risk_level,
        "risk_reasons": claim.risk_reasons or [],
    })

    return result


@router.post("/{claim_id}/analyze")
def analyze_existing_claim(
    claim_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    claim = db.query(Claim).filter(
        Claim.id == claim_id,
        Claim.owner_id == current_user.id,
    ).first()

    if claim is None:
        raise HTTPException(404, "Claim not found.")

    try:
        assessment = assess_claim(
            claim_to_dict(claim),
            db=db,
            exclude_claim_id=claim.id,
            owner_id=current_user.id,
        )

        claim.risk_score = assessment["risk_score"]
        claim.risk_level = assessment["risk_level"]
        claim.risk_reasons = assessment["risk_reasons"]
        claim.status = (
            "pending_review"
            if assessment["review_required"]
            else "submitted"
        )

        db.commit()
        db.refresh(claim)

        return {
            "success": True,
            "claim_id": claim.id,
            "claim_number": claim.claim_number,
            **assessment,
        }

    except Exception:
        db.rollback()
        raise
