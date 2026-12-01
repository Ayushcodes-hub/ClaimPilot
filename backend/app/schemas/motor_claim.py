from pydantic import BaseModel, ConfigDict, Field


class MotorClaimFeatures(BaseModel):

    model_config = ConfigDict(extra="forbid")

    Month: str = Field(min_length=1)
    WeekOfMonth: float
    DayOfWeek: str = Field(min_length=1)
    Make: str = Field(min_length=1)
    AccidentArea: str = Field(min_length=1)
    DayOfWeekClaimed: str = Field(min_length=1)
    MonthClaimed: str = Field(min_length=1)
    WeekOfMonthClaimed: float
    Sex: str = Field(min_length=1)
    MaritalStatus: str = Field(min_length=1)
    Age: float
    Fault: str = Field(min_length=1)
    PolicyType: str = Field(min_length=1)
    VehicleCategory: str = Field(min_length=1)
    VehiclePrice: str = Field(min_length=1)
    Deductible: float
    DriverRating: float
    Days_Policy_Accident: str = Field(min_length=1)
    Days_Policy_Claim: str = Field(min_length=1)
    PastNumberOfClaims: str = Field(min_length=1)
    AgeOfVehicle: str = Field(min_length=1)
    AgeOfPolicyHolder: str = Field(min_length=1)
    PoliceReportFiled: str = Field(min_length=1)
    WitnessPresent: str = Field(min_length=1)
    AgentType: str = Field(min_length=1)
    AddressChange_Claim: str = Field(min_length=1)
    NumberOfCars: str = Field(min_length=1)
    Year: float
    BasePolicy: str = Field(min_length=1)
