import pandas as pd
from pathlib import Path
from fastapi import HTTPException

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "raw"
UNIVERSE_FILE = BASE_DIR / "data" / "universe" / "nse_stocks.csv"


def analyze_stock(symbol: str):

    # Find stock in NSE database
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

    # Load historical data
    data = pd.read_csv(
        file_path,
        index_col=0,
        parse_dates=True
    )

    data = data.dropna(subset=["Close"]).sort_index()

    if len(data) < 2:
        raise HTTPException(400, "Insufficient historical data")

    # Daily returns
    data["Daily_Return"] = data["Close"].pct_change() * 100

    average_return = data["Daily_Return"].mean()
    volatility = data["Daily_Return"].std()

    # Monthly returns
    monthly_returns = (
        (1 + data["Close"].pct_change())
        .resample("ME")
        .prod() - 1
    ) * 100

    # Annual returns
    annual_returns = (
        (1 + data["Close"].pct_change())
        .resample("YE")
        .prod() - 1
    ) * 100

    # Maximum drawdown
    cumulative_max = data["Close"].cummax()

    drawdown = (
        (data["Close"] - cumulative_max)
        / cumulative_max
    ) * 100

    max_drawdown = drawdown.min()

    return {
        "symbol": symbol.upper(),
        "company": stock.iloc[0]["NAME OF COMPANY"],
        "latest_price": round(float(data["Close"].iloc[-1]), 2),
        "average_daily_return": round(float(average_return), 4),
        "daily_volatility": round(float(volatility), 4),
        "maximum_drawdown": round(float(max_drawdown), 2),

        "monthly_returns": [
            {
                "date": str(date.date()),
                "return": round(float(value), 2)
            }
            for date, value in monthly_returns.dropna().items()
        ],

        "annual_returns": [
            {
                "year": str(date.year),
                "return": round(float(value), 2)
            }
            for date, value in annual_returns.dropna().items()
        ]
    }