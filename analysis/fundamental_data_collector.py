import yfinance as yf
import pandas as pd
import os
import time

UNIVERSE_FILE = "data/universe/nse_stocks.csv"
OUTPUT_FILE = "data/processed/fundamental_database.csv"
FAILED_FILE = "data/processed/fundamental_failed.csv"

os.makedirs("data/processed", exist_ok=True)


# Fundamental fields to collect
FIELDS = [
    "symbol",
    "longName",
    "sector",
    "industry",
    "marketCap",
    "trailingPE",
    "forwardPE",
    "priceToBook",
    "returnOnEquity",
    "returnOnAssets",
    "profitMargins",
    "operatingMargins",
    "debtToEquity",
    "currentRatio",
    "revenueGrowth",
    "earningsGrowth",
    "dividendYield",
    "bookValue",
    "trailingEps",
    "totalRevenue",
    "totalDebt",
    "freeCashflow"
]


def load_existing_data():

    if os.path.exists(OUTPUT_FILE):
        return pd.read_csv(OUTPUT_FILE)

    return pd.DataFrame(columns=FIELDS)


def collect_fundamentals(symbol):

    ticker_symbol = symbol + ".NS"

    try:

        stock = yf.Ticker(ticker_symbol)

        info = stock.info

        if not info:
            raise ValueError("No fundamental information available")

        result = {}

        for field in FIELDS:

            result[field] = info.get(field)

        result["symbol"] = symbol

        return result

    except Exception as e:

        print(f"Failed: {symbol} - {e}")

        return None


def main():

    print("\n========== FUNDAMENTAL DATA COLLECTOR ==========")

    universe = pd.read_csv(UNIVERSE_FILE)

    symbols = (
        universe["SYMBOL"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    database = load_existing_data()

    completed_symbols = set(
        database["symbol"]
        .dropna()
        .astype(str)
    )

    pending = [
        symbol for symbol in symbols
        if symbol not in completed_symbols
    ]

    print("Total NSE stocks:", len(symbols))
    print("Already collected:", len(completed_symbols))
    print("Pending:", len(pending))

    failed = []

    for index, symbol in enumerate(pending, start=1):

        print(
            f"\nProcessing {index}/{len(pending)}: {symbol}"
        )

        result = collect_fundamentals(symbol)

        if result is not None:

            database = pd.concat(
                [database, pd.DataFrame([result])],
                ignore_index=True
            )

        else:

            failed.append({
                "symbol": symbol,
                "error": "Data unavailable or request failed"
            })

        # Save progress every 25 stocks
        if index % 25 == 0:

            database.to_csv(
                OUTPUT_FILE,
                index=False
            )

            if failed:

                pd.DataFrame(failed).to_csv(
                    FAILED_FILE,
                    index=False
                )

            print("\nProgress saved!")

        # Avoid sending requests too quickly
        time.sleep(1)

    # Final save
    database.to_csv(
        OUTPUT_FILE,
        index=False
    )

    if failed:

        failed_df = pd.DataFrame(failed)

        if os.path.exists(FAILED_FILE):

            old_failed = pd.read_csv(FAILED_FILE)

            failed_df = pd.concat(
                [old_failed, failed_df],
                ignore_index=True
            )

        failed_df = failed_df.drop_duplicates(
            subset=["symbol"],
            keep="last"
        )

        failed_df.to_csv(
            FAILED_FILE,
            index=False
        )

    print("\n========== COLLECTION COMPLETED ==========")

    print("Fundamental records:", len(database))
    print("Failed in this run:", len(failed))

    print("Saved at:", OUTPUT_FILE)


if __name__ == "__main__":
    main()