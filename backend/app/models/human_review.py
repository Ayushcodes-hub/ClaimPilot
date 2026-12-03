from sqlalchemy import (
    Column, Integer, String, Text, DateTime, JSON,
    Uuid, ForeignKey, UniqueConstraint
)
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class HumanReview(Base):
    __tablename__ = "human_reviews"

    id = Column(Integer, primary_key=True, index=True)

    # The claim owner is the security boundary in the single-account demo.
    # Future organisation access will be added through membership policies.
    owner_id = Column(Uuid(as_uuid=False), nullable=False, index=True)

    claim_id = Column(
        Integer,
        ForeignKey("claims.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Future multi-user assignment fields.
    assigned_to_user_id = Column(Uuid(as_uuid=False), nullable=True)
    reviewer_user_id = Column(Uuid(as_uuid=False), nullable=False)

    reviewer_name = Column(String(150), nullable=False)
    reviewer_email = Column(String(255), nullable=True)
    reviewer_role = Column(
        String(80),
        nullable=False,
        default="motor_claims_examiner",
    )

    review_status = Column(
        String(40),
        nullable=False,
        default="pending",
    )

    checklist = Column(JSON, nullable=False, default=dict)
    notes = Column(Text, nullable=True)
    evidence_references = Column(JSON, nullable=False, default=list)

    outcome = Column(String(50), nullable=True)
    decision_rationale = Column(Text, nullable=True)

    # Append-only application history for this review record.
    history = Column(JSON, nullable=False, default=list)

    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "owner_id",
            "claim_id",
            name="uq_human_reviews_owner_claim",
        ),
    )
