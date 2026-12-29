from fastapi import APIRouter
from backend.services.fundamental_service import get_fundamental_data

router = APIRouter(
    prefix="/api/stocks",
    tags=["Fundamental Analysis"]
)


@router.get("/{symbol}/fundamentals")
def stock_fundamentals(symbol: str):

    return {
        "symbol": symbol.upper(),
        "fundamentals": get_fundamental_data(symbol)
    }
