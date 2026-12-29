import pandas as pd
from pathlib import Path
from fastapi import HTTPException

BASE_DIR = Path(__file__).resolve().parents[2]

FUNDAMENTAL_FILE = (
    BASE_DIR / "data" / "processed" / "fundamental_database.csv"
)


def get_fundamental_data(symbol: str):

    if not FUNDAMENTAL_FILE.exists():
        raise HTTPException(
            404,
            "Fundamental database not found. Run fundamental_data_collector.py first."
        )

    df = pd.read_csv(FUNDAMENTAL_FILE)

    df["symbol"] = df["symbol"].astype(str).str.upper()

    stock = df[df["symbol"] == symbol.upper()]

    if stock.empty:
        raise HTTPException(
            404,
            f"Fundamental data unavailable for {symbol}"
        )

    record = stock.iloc[-1].to_dict()

    # Convert missing and non-JSON numeric values
    result = {}

    for key, value in record.items():

        if pd.isna(value):
            result[key] = None

        elif hasattr(value, "item"):
            result[key] = value.item()

        else:
            result[key] = value

    return result