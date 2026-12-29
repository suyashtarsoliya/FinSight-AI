from fastapi import APIRouter, Query

from backend.services.mutual_fund_service import (
    search_funds,
    get_latest_fund_nav,
    analyze_mutual_fund
)

router = APIRouter(
    prefix="/api/mutual-funds",
    tags=["Mutual Fund Analysis"]
)


@router.get("/search")
def mutual_fund_search(
    query: str = Query(..., min_length=1),
    limit: int = Query(20, ge=1, le=100)
):
    return {
        "results": search_funds(query, limit)
    }


@router.get("/{scheme_code}/latest-nav")
def latest_nav(scheme_code: int):
    return get_latest_fund_nav(scheme_code)


@router.get("/{scheme_code}/analysis")
def mutual_fund_analysis(scheme_code: int):
    return analyze_mutual_fund(scheme_code)