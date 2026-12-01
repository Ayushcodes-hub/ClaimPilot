from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from backend.app.database.connection import get_db
from backend.app.models.claim import Claim

from backend.app.schemas.claim import (
    ClaimCreate,
    ClaimResponse
)

from backend.app.schemas.motor_claim import (
    MotorClaimFeatures
)

from backend.app.intelligence.risk.engine import assess_claim


router = APIRouter(
    prefix="/api/claims",
    tags=["Claims"]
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


@router.post("/", response_model=ClaimResponse)
def create_claim(
    payload: ClaimCreate,
    db: Session = Depends(get_db)
):

    claim_number = (
        "CP-" + uuid4().hex[:10].upper()
    )

    if (
        payload.insurance_type == "health"
        and payload.motor_details is not None
    ):

        raise HTTPException(
            status_code=422,
            detail=(
                "Motor details cannot be attached to a health claim."
            )
        )

    motor_details = (
        payload.motor_details.model_dump()
        if payload.motor_details is not None
        else None
    )

    claim_data = {

        "claim_number": claim_number,

        "claimant_name": payload.claimant_name,

        "insurance_type": payload.insurance_type,

        "policy_number": payload.policy_number,

        "incident_date": payload.incident_date,

        "claimed_amount": payload.claimed_amount,

        "description": payload.description,

        "motor_details": motor_details
    }

    assessment = assess_claim(
        claim_data,
        db=db
    )

    claim = Claim(

        **claim_data,

        status=(
            "pending_review"
            if assessment["review_required"]
            else "submitted"
        ),

        risk_score=assessment["risk_score"],

        risk_level=assessment["risk_level"],

        risk_reasons=assessment["risk_reasons"]
    )

    db.add(claim)

    db.commit()

    db.refresh(claim)

    return claim


@router.put("/{claim_id}/motor-details")
def update_motor_details(
    claim_id: int,
    payload: MotorClaimFeatures,
    db: Session = Depends(get_db)
):

    claim = (
        db.query(Claim)
        .filter(Claim.id == claim_id)
        .first()
    )

    if claim is None:

        raise HTTPException(
            status_code=404,
            detail="Claim not found."
        )

    if claim.insurance_type.lower() != "motor":

        raise HTTPException(
            status_code=422,
            detail=(
                "Motor details are only valid for motor claims."
            )
        )

    claim.motor_details = payload.model_dump()

    db.commit()

    db.refresh(claim)

    return {

        "success": True,

        "claim_id": claim.id,

        "claim_number": claim.claim_number,

        "motor_details_saved": True,

        "message": (
            "Motor details saved. Run model assessment next."
        )
    }


@router.get("/", response_model=list[ClaimResponse])
def list_claims(
    db: Session = Depends(get_db)
):

    return (
        db.query(Claim)
        .order_by(Claim.id.desc())
        .all()
    )


@router.get("/{claim_id}")
def get_claim(
    claim_id: int,
    db: Session = Depends(get_db)
):

    claim = (
        db.query(Claim)
        .filter(Claim.id == claim_id)
        .first()
    )

    if not claim:

        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    result = claim_to_dict(claim)

    result.update({

        "status": claim.status,

        "risk_score": claim.risk_score,

        "risk_level": claim.risk_level,

        "risk_reasons": claim.risk_reasons or []
    })

    return result


@router.post("/{claim_id}/analyze")
def analyze_existing_claim(
    claim_id: int,
    db: Session = Depends(get_db)
):

    claim = (
        db.query(Claim)
        .filter(Claim.id == claim_id)
        .first()
    )

    if not claim:

        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    assessment = assess_claim(
        claim_to_dict(claim),
        db=db,
        exclude_claim_id=claim.id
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

        **assessment
    }
