import pandas as pd
import numpy as np
import os

DATA_FOLDER = "data/raw"
UNIVERSE_FILE = "data/universe/nse_stocks.csv"
OUTPUT_FOLDER = "data/processed"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def analyze_stock_file(filepath, company_names):

    filename = os.path.basename(filepath)
    symbol = filename.replace("_NS.csv", "")

    try:
        data = pd.read_csv(
            filepath,
            index_col=0,
            parse_dates=True
        )

        if "Close" not in data.columns:
            return None

        data["Close"] = pd.to_numeric(
            data["Close"],
            errors="coerce"
        )

        data = data[["Close"]].dropna()
        data = data[data["Close"] > 0]
        data = data.sort_index()

        if len(data) < 60:
            return None

        prices = data["Close"]
        returns = prices.pct_change().dropna()

        latest_price = prices.iloc[-1]

        # Historical returns
        def period_return(days):

            if len(prices) <= days:
                return np.nan

            return (
                prices.iloc[-1] /
                prices.iloc[-days - 1] - 1
            ) * 100

        return_1m = period_return(21)
        return_3m = period_return(63)
        return_6m = period_return(126)
        return_1y = period_return(252)

        # Annualized volatility
        volatility = (
            returns.std() * np.sqrt(252) * 100
        )

        # Maximum drawdown
        running_peak = prices.cummax()

        drawdown = (
            prices / running_peak - 1
        ) * 100

        max_drawdown = drawdown.min()

        # 52-week high and low
        last_year = prices.tail(252)

        high_52w = last_year.max()
        low_52w = last_year.min()

        # Moving averages
        sma_20 = prices.rolling(20).mean().iloc[-1]
        sma_50 = prices.rolling(50).mean().iloc[-1]
        sma_200 = prices.rolling(200).mean().iloc[-1]

        return {
            "Symbol": symbol,
            "Company": company_names.get(symbol, symbol),
            "Current Price": round(latest_price, 2),
            "Return 1M (%)": round(return_1m, 2) if pd.notna(return_1m) else np.nan,
            "Return 3M (%)": round(return_3m, 2) if pd.notna(return_3m) else np.nan,
            "Return 6M (%)": round(return_6m, 2) if pd.notna(return_6m) else np.nan,
            "Return 1Y (%)": round(return_1y, 2) if pd.notna(return_1y) else np.nan,
            "Volatility (%)": round(volatility, 2),
            "Maximum Drawdown (%)": round(max_drawdown, 2),
            "52 Week High": round(high_52w, 2),
            "52 Week Low": round(low_52w, 2),
            "SMA 20": round(sma_20, 2) if pd.notna(sma_20) else np.nan,
            "SMA 50": round(sma_50, 2) if pd.notna(sma_50) else np.nan,
            "SMA 200": round(sma_200, 2) if pd.notna(sma_200) else np.nan,
            "Records": len(data),
            "First Date": str(prices.index[0]),
            "Last Date": str(prices.index[-1])
        }

    except Exception as e:

        print(f"Error processing {symbol}: {e}")
        return None


def main():

    print("\n========== BUILDING STOCK DATABASE ==========")

    universe = pd.read_csv(UNIVERSE_FILE)

    company_names = dict(
        zip(
            universe["SYMBOL"],
            universe["NAME OF COMPANY"]
        )
    )

    files = [
        f for f in os.listdir(DATA_FOLDER)
        if f.endswith("_NS.csv")
    ]

    print("Stock files found:", len(files))

    results = []

    for index, file in enumerate(files, start=1):

        filepath = os.path.join(DATA_FOLDER, file)

        result = analyze_stock_file(
            filepath,
            company_names
        )

        if result is not None:
            results.append(result)

        if index % 100 == 0:
            print(f"Processed {index}/{len(files)} stocks")

    if not results:

        print("No valid stock data found.")
        return

    database = pd.DataFrame(results)

    database = database.sort_values(
        "Symbol"
    ).reset_index(drop=True)

    output_file = os.path.join(
        OUTPUT_FOLDER,
        "stock_master_database.csv"
    )

    database.to_csv(
        output_file,
        index=False
    )

    print("\n========== DATABASE COMPLETED ==========")

    print("Valid stocks:", len(database))
    print("Saved at:", output_file)

    print("\nTop 10 stocks by 1Y historical return:")

    print(
        database.nlargest(
            10,
            "Return 1Y (%)"
        )[
            ["Symbol", "Company", "Current Price", "Return 1Y (%)"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
