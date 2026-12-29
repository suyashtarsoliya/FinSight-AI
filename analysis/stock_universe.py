import pandas as pd
import requests
import os

# NSE official equity security list
NSE_URL = (
    "https://nsearchives.nseindia.com/"
    "content/equities/EQUITY_L.csv"
)

DATA_FOLDER = "data/universe"

os.makedirs(DATA_FOLDER, exist_ok=True)


def download_nse_stocks():

    print("\n========== NSE STOCK UNIVERSE ==========")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/csv,*/*",
        "Referer": "https://www.nseindia.com/"
    }

    try:

        response = requests.get(
            NSE_URL,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        from io import StringIO

        stocks = pd.read_csv(
            StringIO(response.text)
        )

        # Clean column names
        stocks.columns = (
            stocks.columns
            .str.strip()
            .str.upper()
        )

        print("\nAvailable columns:")
        print(stocks.columns.tolist())

        required_columns = [
            "SYMBOL",
            "NAME OF COMPANY",
            "SERIES"
        ]

        for column in required_columns:

            if column not in stocks.columns:
                raise ValueError(
                    f"Missing expected column: {column}"
                )

        # Initially select regular equity shares
        stocks = stocks[
            stocks["SERIES"].astype(str).str.strip() == "EQ"
        ].copy()

        stocks["SYMBOL"] = (
            stocks["SYMBOL"]
            .astype(str)
            .str.strip()
        )

        stocks["YFINANCE_SYMBOL"] = (
            stocks["SYMBOL"] + ".NS"
        )

        stocks = stocks.drop_duplicates(
            subset=["SYMBOL"]
        )

        stocks = stocks.sort_values("SYMBOL")

        output_file = os.path.join(
            DATA_FOLDER,
            "nse_stocks.csv"
        )

        stocks.to_csv(
            output_file,
            index=False
        )

        print("\nDownload successful!")
        print("Total NSE EQ stocks:", len(stocks))
        print("Saved at:", output_file)

        print("\nFirst 10 stocks:")
        print(
            stocks[
                ["SYMBOL", "NAME OF COMPANY", "SERIES"]
            ].head(10)
        )

        return stocks

    except Exception as e:

        print("\nNSE download failed:", e)

        return None


if __name__ == "__main__":

    download_nse_stocks()