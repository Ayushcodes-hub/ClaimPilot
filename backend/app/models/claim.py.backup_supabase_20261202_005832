from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    DateTime,
    JSON
)

from sqlalchemy.sql import func

from backend.app.database.connection import Base


class Claim(Base):

    __tablename__ = "claims"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    claim_number = Column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )

    claimant_name = Column(
        String(150),
        nullable=False
    )

    insurance_type = Column(
        String(30),
        nullable=False
    )

    policy_number = Column(String(100))

    incident_date = Column(String(30))

    claimed_amount = Column(
        Float,
        default=0
    )

    description = Column(Text)

    # Optional structured motor insurance information.
    motor_details = Column(
        JSON,
        nullable=True
    )

    status = Column(
        String(40),
        default="submitted",
        nullable=False
    )

    risk_score = Column(
        Float,
        default=0
    )

    risk_level = Column(
        String(30),
        default="unassessed"
    )

    risk_reasons = Column(
        JSON,
        default=list
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
