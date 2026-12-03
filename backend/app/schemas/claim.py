from typing import Optional, Literal
from decimal import Decimal

from pydantic import BaseModel, Field

from backend.app.schemas.motor_claim import MotorClaimFeatures


class ClaimCreate(BaseModel):

    claimant_name: str = Field(
        min_length=2,
        max_length=150
    )

    insurance_type: Literal["health", "motor"]

    policy_number: Optional[str] = None

    incident_date: Optional[str] = None

    claimed_amount: Decimal = Field(ge=Decimal('0.00'), max_digits=14, decimal_places=2)

    description: Optional[str] = None

    motor_details: Optional[MotorClaimFeatures] = None


class ClaimResponse(BaseModel):

    id: int
    claim_number: str
    claimant_name: str
    insurance_type: str

    policy_number: Optional[str]

    incident_date: Optional[str] = None

    claimed_amount: Decimal

    status: str

    risk_score: float

    risk_level: str

    motor_details: Optional[dict] = None

    model_config = {
        "from_attributes": True
    }
