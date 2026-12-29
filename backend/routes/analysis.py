from analysis.stock_recommendation import recommend_stocks, STOCKS
from analysis.risk_analysis import calculate_risk_metrics
from fastapi import APIRouter, HTTPException
from pathlib import Path
import pandas as pd

from backend.services.stock_service import analyze_stock
from analysis.technical_analysis import get_latest_technical_analysis

router = APIRouter(prefix="/api/stocks", tags=["Stock Analysis"])

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "raw"
UNIVERSE_FILE = BASE_DIR / "data" / "universe" / "nse_stocks.csv"


@router.get("/{symbol}/analysis")
def stock_analysis(symbol: str):
    return analyze_stock(symbol)


@router.get("/{symbol}/technical-analysis")
def technical_analysis(symbol: str):
    universe = pd.read_csv(UNIVERSE_FILE)

    stock = universe[
        universe["SYMBOL"].str.upper() == symbol.upper()
    ]

    if stock.empty:
        raise HTTPException(404, "Stock not found")

    ticker = stock.iloc[0]["YFINANCE_SYMBOL"]
    filename = ticker.replace(".NS", "_NS.csv")
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise HTTPException(
            404,
            f"Historical data unavailable for {symbol}"
        )

    data = pd.read_csv(file_path, index_col=0, parse_dates=True)
    data = data.dropna(subset=["Close"]).sort_index()

    if len(data) < 2:
        raise HTTPException(400, "Insufficient historical data")

    return {
        "symbol": symbol.upper(),
        "company": stock.iloc[0]["NAME OF COMPANY"],
        "technical_analysis": get_latest_technical_analysis(data)
    }
@router.get("/{symbol}/risk-analysis")
def risk_analysis(symbol: str):

    universe = pd.read_csv(UNIVERSE_FILE)

    stock = universe[
        universe["SYMBOL"].str.upper() == symbol.upper()
    ]

    if stock.empty:
        raise HTTPException(404, "Stock not found")

    ticker = stock.iloc[0]["YFINANCE_SYMBOL"]
    filename = ticker.replace(".NS", "_NS.csv")
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise HTTPException(
            404,
            f"Historical data unavailable for {symbol}"
        )

    data = pd.read_csv(file_path, index_col=0, parse_dates=True)
    data = data.dropna(subset=["Close"]).sort_index()

    if len(data) < 2:
        raise HTTPException(400, "Insufficient historical data")

    return {
        "symbol": symbol.upper(),
        "company": stock.iloc[0]["NAME OF COMPANY"],
        "risk_analysis": calculate_risk_metrics(data)
    }
@router.get("/{symbol}/recommendations")
def stock_recommendations(
    symbol: str,
    investment_horizon: str = "Medium-term (3–12 months)",
    risk_preference: str = "Moderate Risk"
):

    # Find selected stock in the recommendation engine
    selected_stock = None

    for name, filename in STOCKS.items():
        if filename.replace("_NS.csv", "").upper() == symbol.upper():
            selected_stock = name
            break

    if selected_stock is None:
        raise HTTPException(
            404,
            "Stock is not supported by the recommendation engine"
        )

    # Generate recommendations
    recommendations = recommend_stocks(
        selected_stock,
        investment_horizon,
        risk_preference
    )

    if recommendations.empty:
        return {
            "symbol": symbol.upper(),
            "total_recommendations": 0,
            "recommendations": []
        }

    # Clean missing values for JSON
    recommendations = recommendations.astype(object).where(
        pd.notna(recommendations),
        None
    )

    return {
        "symbol": symbol.upper(),
        "selected_stock": selected_stock,
        "investment_horizon": investment_horizon,
        "risk_preference": risk_preference,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations.to_dict(
            orient="records"
        )
    }