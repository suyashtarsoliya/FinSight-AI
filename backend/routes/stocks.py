import pandas as pd
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/api/stocks", tags=["Stocks"])

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

STOCK_FILE = BASE_DIR / "data" / "universe" / "nse_stocks.csv"


def load_stocks():

    if not STOCK_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="NSE stock database not found"
        )

    df = pd.read_csv(STOCK_FILE)

    # Only equity stocks
    df = df[df["SERIES"] == "EQ"]

    return df.fillna("")


@router.get("/")
def get_stocks(
    search: str = Query(default="", description="Search stock symbol or company name"),
    limit: int = Query(default=100, ge=1, le=2500)
):

    df = load_stocks()

    if search:
        mask = (
            df["SYMBOL"].str.contains(search, case=False, na=False)
            | df["NAME OF COMPANY"].str.contains(search, case=False, na=False)
        )

        df = df[mask]

    stocks = df.head(limit).to_dict(orient="records")

    return {
        "total": len(stocks),
        "stocks": stocks
    }


@router.get("/{symbol}")
def get_stock(symbol: str):

    df = load_stocks()

    stock = df[
        df["SYMBOL"].str.upper() == symbol.upper()
    ]

    if stock.empty:
        raise HTTPException(
            status_code=404,
            detail="Stock not found"
        )

    return stock.iloc[0].to_dict()