from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List

from backend.services.mutual_fund_comparison_service import compare_mutual_funds

router = APIRouter(
    prefix="/api/mutual-funds",
    tags=["Mutual Fund Comparison"]
)


class ComparisonRequest(BaseModel):

    scheme_codes: List[int] = Field(
        min_length=2,
        max_length=4
    )


@router.post("/compare")
def mutual_fund_comparison(request: ComparisonRequest):

    if len(set(request.scheme_codes)) != len(request.scheme_codes):
        from fastapi import HTTPException
        raise HTTPException(
            status_code=400,
            detail="Duplicate scheme codes are not allowed."
        )

    return compare_mutual_funds(request.scheme_codes)