from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.services.sip_service import run_sip_simulation

router = APIRouter(
    prefix="/api/sip",
    tags=["SIP Investment Simulator"]
)


class SIPRequest(BaseModel):

    scheme_code: int = Field(gt=0)

    monthly_amount: float = Field(
        ge=500,
        le=1000000
    )

    years: int = Field(
        ge=1,
        le=20
    )

    expected_return: float = Field(
        ge=0,
        le=50
    )

    historical_period: int = Field(
        ge=1,
        le=10
    )


@router.post("/simulate")
def sip_simulator(request: SIPRequest):

    return run_sip_simulation(
        scheme_code=request.scheme_code,
        monthly_amount=request.monthly_amount,
        years=request.years,
        expected_return=request.expected_return,
        historical_period=request.historical_period
    )