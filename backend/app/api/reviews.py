from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.connection import get_user_db
from backend.app.models.claim import Claim
from backend.app.models.human_review import HumanReview


router = APIRouter(prefix="/api/reviews", tags=["Human Reviews"])

CHECKLIST_KEYS = {
    "identity_verified",
    "policy_verified",
    "incident_date_verified",
    "vehicle_details_verified",
    "documents_checked",
    "discrepancies_assessed",
}

ALLOWED_OUTCOMES = {
    "request_information",
    "return_for_verification",
    "escalate",
    "recommend_approval",
    "recommend_rejection",
    "complete_review",
}


class ReviewUpdate(BaseModel):
    checklist: dict[str, bool] = Field(default_factory=dict)
    notes: str = Field(default="", max_length=10000)
    evidence_references: list[str] = Field(default_factory=list)
    action: Literal[
        "save",
        "request_information",
        "return_for_verification",
        "escalate",
        "recommend_approval",
        "recommend_rejection",
        "complete_review",
    ] = "save"
    decision_rationale: str = Field(default="", max_length=10000)


def serialize_review(review: HumanReview):
    return {
        "id": review.id,
        "claim_id": review.claim_id,
        "reviewer": {
            "user_id": review.reviewer_user_id,
            "name": review.reviewer_name,
            "email": review.reviewer_email,
            "role": review.reviewer_role,
        },
        "assigned_to_user_id": review.assigned_to_user_id,
        "review_status": review.review_status,
        "checklist": review.checklist or {},
        "notes": review.notes or "",
        "evidence_references": review.evidence_references or [],
        "outcome": review.outcome,
        "decision_rationale": review.decision_rationale or "",
        "history": review.history or [],
        "started_at": review.started_at,
        "completed_at": review.completed_at,
        "created_at": review.created_at,
        "updated_at": review.updated_at,
    }


def get_owned_claim(claim_id: int, current_user, db: Session, lock: bool = False):
    query = db.query(Claim).filter(
        Claim.id == claim_id,
        Claim.owner_id == current_user.id,
    )
    if lock:
        query = query.with_for_update()
    claim = query.first()
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found.")
    return claim


@router.get("/queue")
def review_queue(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    claims = (
        db.query(Claim)
        .filter(Claim.owner_id == current_user.id)
        .order_by(Claim.id.desc())
        .all()
    )

    reviews = {
        row.claim_id: row
        for row in db.query(HumanReview)
        .filter(HumanReview.owner_id == current_user.id)
        .all()
    }

    result = []
    for claim in claims:
        review = reviews.get(claim.id)
        if review and review.review_status in {"completed"}:
            continue

        result.append({
            "claim_id": claim.id,
            "claim_number": claim.claim_number,
            "claimant_name": claim.claimant_name,
            "insurance_type": claim.insurance_type,
            "claimed_amount": claim.claimed_amount,
            "risk_score": claim.risk_score,
            "risk_level": claim.risk_level,
            "claim_status": claim.status,
            "review_status": review.review_status if review else "pending",
            "reviewer_name": review.reviewer_name if review else None,
            "outcome": review.outcome if review else None,
        })

    total = len(result)
    items = result[offset:offset + limit]
    return {
        "success": True,
        "count": total,
        "total": total,
        "items": items,
        "limit": limit,
        "offset": offset,
        "has_more": offset + len(items) < total,
    }


@router.get("/claims/{claim_id}")
def get_human_review(
    claim_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    get_owned_claim(claim_id, current_user, db)

    review = (
        db.query(HumanReview)
        .filter(
            HumanReview.claim_id == claim_id,
            HumanReview.owner_id == current_user.id,
        )
        .first()
    )

    if review is None:
        return {
            "success": True,
            "review": None,
            "review_required": True,
        }

    return {
        "success": True,
        "review": serialize_review(review),
        "review_required": True,
    }


@router.put("/claims/{claim_id}")
def save_human_review(
    claim_id: int,
    payload: ReviewUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    claim = get_owned_claim(claim_id, current_user, db, lock=True)

    unknown = set(payload.checklist) - CHECKLIST_KEYS
    if unknown:
        raise HTTPException(
            status_code=422,
            detail=f"Unknown checklist fields: {', '.join(sorted(unknown))}",
        )

    if payload.action not in ALLOWED_OUTCOMES | {"save"}:
        raise HTTPException(status_code=422, detail="Invalid review action.")

    if payload.action in {
        "recommend_approval",
        "recommend_rejection",
        "complete_review",
    } and not payload.decision_rationale.strip():
        raise HTTPException(
            status_code=422,
            detail="A written rationale is required for this action.",
        )

    review = (
        db.query(HumanReview)
        .filter(
            HumanReview.claim_id == claim_id,
            HumanReview.owner_id == current_user.id,
        )
        .with_for_update()
        .first()
    )

    required_checklist = {
        "identity_verified",
        "policy_verified",
        "incident_date_verified",
        "documents_checked",
        "discrepancies_assessed",
    }
    if claim.insurance_type == "motor":
        required_checklist.add("vehicle_details_verified")

    merged_checklist = {
        **(review.checklist or {} if review else {}),
        **payload.checklist,
    }

    if payload.action in {
        "recommend_approval",
        "recommend_rejection",
        "complete_review",
    }:
        missing = sorted(
            key for key in required_checklist
            if merged_checklist.get(key) is not True
        )
        if missing:
            raise HTTPException(
                status_code=422,
                detail="Required checklist items are incomplete: "
                + ", ".join(missing),
            )

    now = datetime.now(timezone.utc)
    email = current_user.claims.get("email")
    reviewer_name = (
        current_user.claims.get("user_metadata", {}).get("full_name")
        or current_user.claims.get("user_metadata", {}).get("name")
        or (email.split("@")[0] if email else "Signed-in reviewer")
    )

    if review is None:
        review = HumanReview(
            owner_id=current_user.id,
            claim_id=claim.id,
            assigned_to_user_id=current_user.id,
            reviewer_user_id=current_user.id,
            reviewer_name=reviewer_name,
            reviewer_email=email,
            reviewer_role=(
                "health_claims_examiner"
                if claim.insurance_type == "health"
                else "motor_claims_examiner"
            ),
            review_status="pending",
            checklist={},
            evidence_references=[],
            history=[],
        )
        db.add(review)
        db.flush()

    if review.review_status == "completed":
        raise HTTPException(
            status_code=409,
            detail="This review is completed and cannot be edited.",
        )

    review.checklist = {
        **(review.checklist or {}),
        **payload.checklist,
    }
    review.notes = payload.notes.strip()
    review.evidence_references = [
        item.strip()[:500]
        for item in payload.evidence_references
        if item.strip()
    ]

    action = payload.action
    review.outcome = action if action != "save" else review.outcome

    if action == "save":
        review.review_status = "in_progress"
    elif action == "request_information":
        review.review_status = "awaiting_information"
    elif action == "return_for_verification":
        review.review_status = "verification_required"
    elif action == "escalate":
        review.review_status = "escalated"
    elif action in {"recommend_approval", "recommend_rejection"}:
        review.review_status = "recommendation_recorded"
    elif action == "complete_review":
        review.review_status = "completed"
        review.completed_at = now

    if review.started_at is None:
        review.started_at = now

    if payload.decision_rationale.strip():
        review.decision_rationale = payload.decision_rationale.strip()

    event = {
        "action": action,
        "status": review.review_status,
        "actor_user_id": current_user.id,
        "actor_name": reviewer_name,
        "at": now.isoformat(),
        "rationale": payload.decision_rationale.strip(),
    }
    review.history = [*(review.history or []), event]

    # Completing a review must not decide or close the underlying claim.
    if action != "complete_review":
        claim.status = "pending_review"

    try:
        db.commit()
        db.refresh(review)
        return {
            "success": True,
            "message": "Human review saved.",
            "review": serialize_review(review),
        }
    except Exception:
        db.rollback()
        raise
