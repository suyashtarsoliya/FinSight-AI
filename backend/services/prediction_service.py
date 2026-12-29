from pathlib import Path
import pandas as pd
from fastapi import HTTPException

from analysis.prediction_engine import train_prediction_model

BASE_DIR = Path(__file__).resolve().parents[2]
UNIVERSE_FILE = BASE_DIR / "data" / "universe" / "nse_stocks.csv"


def predict_stock(symbol: str):

    universe = pd.read_csv(UNIVERSE_FILE)

    stock = universe[
        universe["SYMBOL"].str.upper() == symbol.upper()
    ]

    if stock.empty:
        raise HTTPException(404, "Stock not found")

    ticker = stock.iloc[0]["YFINANCE_SYMBOL"]
    filename = ticker.replace(".NS", "_NS.csv")

    try:
        results = train_prediction_model(filename)

    except FileNotFoundError:
        raise HTTPException(
            404,
            f"Historical data unavailable for {symbol}"
        )

    except ValueError as error:
        raise HTTPException(400, str(error))

    return {
        "symbol": symbol.upper(),
        "company": stock.iloc[0]["NAME OF COMPANY"],
        "prediction": results
    }