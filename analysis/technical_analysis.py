import pandas as pd


def calculate_technical_indicators(data):
    data = data.copy()

    required_columns = ["Close", "High", "Low"]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(f"Missing required column: {column}")

    close = data["Close"]

    # Simple Moving Averages
    data["SMA_20"] = close.rolling(20).mean()
    data["SMA_50"] = close.rolling(50).mean()
    data["SMA_200"] = close.rolling(200).mean()

    # Exponential Moving Averages
    data["EMA_20"] = close.ewm(span=20, adjust=False).mean()
    data["EMA_50"] = close.ewm(span=50, adjust=False).mean()

    # RSI
    delta = close.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    rs = avg_gain / avg_loss
    data["RSI"] = 100 - (100 / (1 + rs))

    # MACD
    ema_12 = close.ewm(span=12, adjust=False).mean()
    ema_26 = close.ewm(span=26, adjust=False).mean()

    data["MACD"] = ema_12 - ema_26
    data["MACD_Signal"] = data["MACD"].ewm(
        span=9,
        adjust=False
    ).mean()

    data["MACD_Histogram"] = (
        data["MACD"] - data["MACD_Signal"]
    )

    # Bollinger Bands
    middle_band = close.rolling(20).mean()
    std = close.rolling(20).std()

    data["BB_Upper"] = middle_band + (2 * std)
    data["BB_Lower"] = middle_band - (2 * std)

    # Average True Range
    previous_close = close.shift(1)

    tr = pd.concat([
        data["High"] - data["Low"],
        (data["High"] - previous_close).abs(),
        (data["Low"] - previous_close).abs()
    ], axis=1).max(axis=1)

    data["ATR"] = tr.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    return data


def get_latest_technical_analysis(data):
    data = calculate_technical_indicators(data)

    latest = data.iloc[-1]

    def get_value(column):
        value = latest[column]
        return round(float(value), 2) if pd.notna(value) else None

    rsi = get_value("RSI")

    if rsi is None:
        rsi_signal = "Insufficient Data"
    elif rsi >= 70:
        rsi_signal = "Overbought"
    elif rsi <= 30:
        rsi_signal = "Oversold"
    else:
        rsi_signal = "Neutral"

    macd = get_value("MACD")
    macd_signal = get_value("MACD_Signal")

    if macd is None or macd_signal is None:
        macd_signal_text = "Insufficient Data"
    elif macd > macd_signal:
        macd_signal_text = "Bullish"
    else:
        macd_signal_text = "Bearish"

    price = get_value("Close")
    sma_50 = get_value("SMA_50")
    sma_200 = get_value("SMA_200")

    if sma_50 is None or sma_200 is None:
        trend = "Insufficient Data"
    elif price > sma_50 and price > sma_200:
        trend = "Strong Uptrend"
    elif price < sma_50 and price < sma_200:
        trend = "Strong Downtrend"
    else:
        trend = "Mixed Trend"

    return {
        "latest_price": price,
        "indicators": {
            "RSI": rsi,
            "SMA_20": get_value("SMA_20"),
            "SMA_50": sma_50,
            "SMA_200": sma_200,
            "EMA_20": get_value("EMA_20"),
            "EMA_50": get_value("EMA_50"),
            "MACD": macd,
            "MACD_Signal": macd_signal,
            "MACD_Histogram": get_value("MACD_Histogram"),
            "Bollinger_Upper": get_value("BB_Upper"),
            "Bollinger_Lower": get_value("BB_Lower"),
            "ATR": get_value("ATR")
        },
        "signals": {
            "RSI": rsi_signal,
            "MACD": macd_signal_text,
            "Trend": trend
        }
    }