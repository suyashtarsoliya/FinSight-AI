from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List

from backend.services.portfolio_service import analyze_portfolio

router = APIRouter(
    prefix="/api/portfolio",
    tags=["Portfolio Analysis"]
)


class Holding(BaseModel):

    stock: str

    investment_amount: float = Field(gt=0)

    investment_horizon: str = "Medium-term (3–12 months)"

    target_return: float = Field(default=15, gt=0, le=500)

    acceptable_loss: float = Field(default=8, gt=0, le=100)

    risk_preference: str = "Moderate Risk"


class PortfolioRequest(BaseModel):

    holdings: List[Holding] = Field(min_length=1, max_length=10)


@router.post("/analyze")
def portfolio_analysis(request: PortfolioRequest):

    return analyze_portfolio(request.holdings)