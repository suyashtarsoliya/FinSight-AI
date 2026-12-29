import pandas as pd
import yfinance as yf
import os
import time

# Configuration
UNIVERSE_FILE = "data/universe/nse_stocks.csv"
DATA_FOLDER = "data/raw"
FAILED_FILE = "data/universe/failed_stocks.csv"

BATCH_SIZE = 20
PERIOD = "5y"

os.makedirs(DATA_FOLDER, exist_ok=True)


def load_stock_universe():

    stocks = pd.read_csv(UNIVERSE_FILE)

    symbols = (
        stocks["SYMBOL"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    return symbols


def download_batch(symbols):

    ticker_map = {
        symbol: f"{symbol}.NS"
        for symbol in symbols
    }

    try:

        data = yf.download(
            list(ticker_map.values()),
            period=PERIOD,
            interval="1d",
            auto_adjust=True,
            group_by="ticker",
            threads=True,
            progress=False
        )

    except Exception as e:

        print("Batch download error:", e)
        return []

    failed = []

    for symbol, ticker in ticker_map.items():

        try:

            if data.empty:
                raise ValueError("Empty batch response")

            if isinstance(data.columns, pd.MultiIndex):

                if ticker not in data.columns.get_level_values(0):
                    raise ValueError("Ticker missing from response")

                stock_data = data[ticker].copy()

            else:

                if len(symbols) != 1:
                    raise ValueError("Unexpected response format")

                stock_data = data.copy()

            stock_data = stock_data.dropna(how="all")

            if stock_data.empty or "Close" not in stock_data.columns:
                raise ValueError("No valid historical data")

            stock_data["Close"] = pd.to_numeric(
                stock_data["Close"],
                errors="coerce"
            )

            stock_data = stock_data.dropna(subset=["Close"])

            if stock_data.empty:
                raise ValueError("No valid closing prices")

            filename = os.path.join(
                DATA_FOLDER,
                f"{symbol.replace('.', '_')}_NS.csv"
            )

            stock_data.to_csv(filename)

            print(f"Downloaded: {symbol}")

        except Exception as e:

            print(f"Failed: {symbol} - {e}")
            failed.append({
                "SYMBOL": symbol,
                "ERROR": str(e)
            })

    return failed


def main():

    print("\n========== BULK STOCK DATA COLLECTOR ==========")

    symbols = load_stock_universe()

    print("Total stocks:", len(symbols))

    pending = []

    for symbol in symbols:

        filename = os.path.join(
            DATA_FOLDER,
            f"{symbol.replace('.', '_')}_NS.csv"
        )

        if not os.path.exists(filename):
            pending.append(symbol)

    print("Already downloaded:", len(symbols) - len(pending))
    print("Pending downloads:", len(pending))

    failed = []

    total_batches = (
        len(pending) + BATCH_SIZE - 1
    ) // BATCH_SIZE

    for start in range(0, len(pending), BATCH_SIZE):

        batch = pending[start:start + BATCH_SIZE]

        batch_number = start // BATCH_SIZE + 1

        print(
            f"\nBatch {batch_number}/{total_batches}"
        )

        failed.extend(download_batch(batch))

        time.sleep(2)

    if failed:

        failed_df = pd.DataFrame(failed)

        if os.path.exists(FAILED_FILE):

            old_failed = pd.read_csv(FAILED_FILE)

            failed_df = pd.concat(
                [old_failed, failed_df],
                ignore_index=True
            )

            failed_df = failed_df.drop_duplicates(
                subset=["SYMBOL"],
                keep="last"
            )

        failed_df.to_csv(
            FAILED_FILE,
            index=False
        )

    print("\n========== COLLECTION SUMMARY ==========")

    print("Total stocks:", len(symbols))
    print("Downloaded or previously available:", len(symbols) - len(pending) + len(pending) - len(failed))
    print("Failed in this run:", len(failed))

    print("\nCollection process finished!")


if __name__ == "__main__":
    main()
