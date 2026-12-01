
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from backend.app.database.connection import get_db
from backend.app.models.claim import Claim
from backend.app.schemas.claim import ClaimCreate, ClaimResponse

router = APIRouter(prefix="/api/claims", tags=["Claims"])

@router.post("/", response_model=ClaimResponse)
def create_claim(
    payload: ClaimCreate,
    db: Session = Depends(get_db)
):
    claim = Claim(
        claim_number="CP-" + uuid4().hex[:10].upper(),
        claimant_name=payload.claimant_name,
        insurance_type=payload.insurance_type,
        policy_number=payload.policy_number,
        incident_date=payload.incident_date,
        claimed_amount=payload.claimed_amount,
        description=payload.description,
        status="submitted"
    )

    db.add(claim)
    db.commit()
    db.refresh(claim)

    return claim


@router.get("/", response_model=list[ClaimResponse])
def list_claims(db: Session = Depends(get_db)):
    return db.query(Claim).order_by(
        Claim.id.desc()
    ).all()


@router.get("/{claim_id}", response_model=ClaimResponse)
def get_claim(
    claim_id: int,
    db: Session = Depends(get_db)
):
    claim = db.query(Claim).filter(
        Claim.id == claim_id
    ).first()

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    return claim
