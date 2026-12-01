
from pydantic import BaseModel, Field
from typing import Optional, Literal

class ClaimCreate(BaseModel):
    claimant_name: str = Field(min_length=2, max_length=150)
    insurance_type: Literal["health", "motor"]
    policy_number: Optional[str] = None
    incident_date: Optional[str] = None
    claimed_amount: float = Field(ge=0)
    description: Optional[str] = None

class ClaimResponse(BaseModel):
    id: int
    claim_number: str
    claimant_name: str
    insurance_type: str
    policy_number: Optional[str]
    claimed_amount: float
    status: str
    risk_score: float
    risk_level: str

    model_config = {"from_attributes": True}
