from decimal import Decimal

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Numeric,
    Text,
    DateTime,
    JSON,
    Uuid,
    UniqueConstraint,
)
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)

    owner_id = Column(
        Uuid(as_uuid=False),
        nullable=False,
        index=True,
    )

    claim_number = Column(
        String(50),
        unique=True,
        nullable=False,
    )

    claimant_name = Column(String(150), nullable=False)
    insurance_type = Column(String(30), nullable=False)
    policy_number = Column(String(100))
    incident_date = Column(String(30))
    claimed_amount = Column(Numeric(14, 2), nullable=False, default=Decimal('0.00'))
    description = Column(Text)

    motor_details = Column(JSON, nullable=True)

    status = Column(String(40), default="submitted", nullable=False)
    risk_score = Column(Float, default=0)
    risk_level = Column(String(30), default="unassessed")
    risk_reasons = Column(JSON, default=list)

    __table_args__ = (
        UniqueConstraint(
            "owner_id", "claim_number",
            name="uq_claims_owner_claim_number",
        ),
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
