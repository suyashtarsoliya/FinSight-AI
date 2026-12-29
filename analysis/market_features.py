import pandas as pd
import numpy as np


def add_market_features(df):
    """
    Adds additional technical indicators to stock data.
    Uses only historical and current-day information.
    """

    df = df.copy()

    # Ensure data is sorted chronologically
    df = df.sort_values("Date").reset_index(drop=True)

    close = df["Close"]
    high = df["High"]
    low = df["Low"]

    # --------------------------------
    # 1. MACD
    # --------------------------------

    ema_12 = close.ewm(span=12, adjust=False).mean()
    ema_26 = close.ewm(span=26, adjust=False).mean()

    macd = ema_12 - ema_26
    macd_signal = macd.ewm(span=9, adjust=False).mean()

    # Normalize by closing price
    df["MACD_Pct"] = macd / close
    df["MACD_Signal_Pct"] = macd_signal / close
    df["MACD_Histogram_Pct"] = (macd - macd_signal) / close

    # --------------------------------
    # 2. Bollinger Bands
    # --------------------------------

    sma_20 = close.rolling(window=20).mean()
    std_20 = close.rolling(window=20).std()

    upper_band = sma_20 + (2 * std_20)
    lower_band = sma_20 - (2 * std_20)

    band_width = upper_band - lower_band

    df["BB_Position"] = (
        (close - lower_band) / band_width.replace(0, np.nan)
    )

    df["BB_Width"] = band_width / sma_20

    # --------------------------------
    # 3. Average True Range (ATR)
    # --------------------------------

    previous_close = close.shift(1)

    true_range = pd.concat(
        [
            high - low,
            (high - previous_close).abs(),
            (low - previous_close).abs()
        ],
        axis=1
    ).max(axis=1)

    atr_14 = true_range.rolling(window=14).mean()

    # Normalize ATR
    df["ATR_14_Pct"] = atr_14 / close

    # --------------------------------
    # Clean invalid values
    # --------------------------------

    df.replace([np.inf, -np.inf], np.nan, inplace=True)

    return df

if __name__ == "__main__":

    df = pd.read_csv("data/raw/RELIANCE_NS.csv")

    result = add_market_features(df)

    new_features = [
        "MACD_Pct",
        "MACD_Signal_Pct",
        "MACD_Histogram_Pct",
        "BB_Position",
        "BB_Width",
        "ATR_14_Pct"
    ]

    print("\nNEW MARKET FEATURES:")
    print(result[new_features].tail(10))

    print("\nFEATURES CREATED SUCCESSFULLY!")