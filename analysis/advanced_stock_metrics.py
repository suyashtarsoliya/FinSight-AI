import pandas as pd
import numpy as np
import os

DATA_FOLDER = "data/raw"
OUTPUT_FOLDER = "data/processed"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def calculate_cagr(prices, years):

    target_date = prices.index[-1] - pd.DateOffset(
        years=years
    )

    historical = prices[prices.index <= target_date]

    if historical.empty:
        return np.nan

    start_price = historical.iloc[-1]
    end_price = prices.iloc[-1]

    actual_days = (
        prices.index[-1] - historical.index[-1]
    ).days

    if start_price <= 0 or actual_days <= 0:
        return np.nan

    return (
        (end_price / start_price)
        ** (365.25 / actual_days) - 1
    ) * 100


def calculate_rsi(prices):

    delta = prices.diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean()

    avg_loss = losses.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    rsi = 100 - (100 / (1 + rs))

    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain > 0),
        100
    )

    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain == 0),
        50
    )

    return rsi.iloc[-1]


def analyze_stock(filepath):

    symbol = os.path.basename(filepath).replace(
        "_NS.csv", ""
    )

    try:

        data = pd.read_csv(
            filepath,
            index_col=0,
            parse_dates=True
        )

        data.index = pd.to_datetime(
            data.index,
            errors="coerce"
        )

        data = data[~data.index.isna()]
        data = data.sort_index()

        data = data[~data.index.duplicated(keep="last")]

        if "Close" not in data.columns:
            return None

        prices = pd.to_numeric(
            data["Close"],
            errors="coerce"
        ).dropna()

        prices = prices[prices > 0]

        if len(prices) < 60:
            return None

        returns = prices.pct_change().dropna()

        # Historical growth
        cagr_3y = calculate_cagr(prices, 3)
        cagr_5y = calculate_cagr(prices, 5)

        # Risk metrics
        annual_volatility = (
            returns.std() * np.sqrt(252) * 100
        )

        negative_returns = returns[returns < 0]

        downside_volatility = (
            negative_returns.std() * np.sqrt(252) * 100
            if len(negative_returns) > 1
            else 0
        )

        running_peak = prices.cummax()

        drawdown = (
            prices / running_peak - 1
        ) * 100

        max_drawdown = drawdown.min()

        # Momentum
        rsi = calculate_rsi(prices)

        latest_price = prices.iloc[-1]

        sma_20 = prices.rolling(20).mean().iloc[-1]
        sma_50 = prices.rolling(50).mean().iloc[-1]
        sma_200 = prices.rolling(200).mean().iloc[-1]

        # Monthly consistency
        monthly_prices = prices.resample("ME").last()

        monthly_returns = (
            monthly_prices.pct_change().dropna()
        )

        positive_months = (
            (monthly_returns > 0).mean() * 100
            if len(monthly_returns) > 0
            else np.nan
        )

        # Rolling 63-trading-day returns
        rolling_returns = prices.pct_change(63).dropna()

        positive_rolling_periods = (
            (rolling_returns > 0).mean() * 100
            if len(rolling_returns) > 0
            else np.nan
        )

        rolling_return_std = (
            rolling_returns.std() * 100
            if len(rolling_returns) > 1
            else np.nan
        )

        # Trading volume
        if "Volume" in data.columns:

            volume = pd.to_numeric(
                data["Volume"],
                errors="coerce"
            )

            average_volume = volume.tail(20).mean()

            average_traded_value = (
                (prices * volume.reindex(prices.index))
                .tail(20)
                .mean()
            )

        else:

            average_volume = np.nan
            average_traded_value = np.nan

        return {
            "Symbol": symbol,
            "Latest Price": round(latest_price, 2),

            "3Y CAGR (%)": round(cagr_3y, 2)
            if pd.notna(cagr_3y) else np.nan,

            "5Y CAGR (%)": round(cagr_5y, 2)
            if pd.notna(cagr_5y) else np.nan,

            "Annual Volatility (%)": round(annual_volatility, 2),

            "Downside Volatility (%)": round(downside_volatility, 2),

            "Maximum Drawdown (%)": round(max_drawdown, 2),

            "RSI": round(rsi, 2)
            if pd.notna(rsi) else np.nan,

            "SMA 20": round(sma_20, 2)
            if pd.notna(sma_20) else np.nan,

            "SMA 50": round(sma_50, 2)
            if pd.notna(sma_50) else np.nan,

            "SMA 200": round(sma_200, 2)
            if pd.notna(sma_200) else np.nan,

            "Positive Months (%)": round(positive_months, 2)
            if pd.notna(positive_months) else np.nan,

            "Positive Rolling Periods (%)": round(
                positive_rolling_periods, 2
            ) if pd.notna(positive_rolling_periods) else np.nan,

            "Rolling Return Std (%)": round(
                rolling_return_std, 2
            ) if pd.notna(rolling_return_std) else np.nan,

            "Average Volume": round(average_volume, 0)
            if pd.notna(average_volume) else np.nan,

            "Average Traded Value": round(average_traded_value, 2)
            if pd.notna(average_traded_value) else np.nan,

            "Records": len(prices),
            "Data As Of": str(prices.index[-1].date())
        }

    except Exception as e:

        print(f"Error in {symbol}: {e}")
        return None


def main():

    print("\n========== ADVANCED STOCK RESEARCH ENGINE ==========")

    files = [
        f for f in os.listdir(DATA_FOLDER)
        if f.endswith("_NS.csv")
    ]

    results = []

    for i, file in enumerate(files, start=1):

        result = analyze_stock(
            os.path.join(DATA_FOLDER, file)
        )

        if result is not None:
            results.append(result)

        if i % 100 == 0:
            print(f"Processed {i}/{len(files)}")

    if not results:
        print("No valid stocks found.")
        return

    database = pd.DataFrame(results)

    database = database.sort_values(
        "Symbol"
    ).reset_index(drop=True)

    output_file = os.path.join(
        OUTPUT_FOLDER,
        "advanced_stock_database.csv"
    )

    database.to_csv(
        output_file,
        index=False
    )

    print("\n========== COMPLETED ==========")

    print("Total files:", len(files))
    print("Successfully analysed:", len(database))

    print("\nTop 10 stocks by 3Y CAGR:")

    print(
        database.nlargest(
            10, "3Y CAGR (%)"
        )[
            ["Symbol", "Latest Price", "3Y CAGR (%)",
             "Annual Volatility (%)", "Maximum Drawdown (%)"]
        ].to_string(index=False)
    )

    print("\nSaved at:", output_file)


if __name__ == "__main__":
    main()
