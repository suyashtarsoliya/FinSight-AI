
import pandas as pd
import numpy as np
import os

STOCKS = {
    "Reliance": "RELIANCE_NS.csv",
    "TCS": "TCS_NS.csv",
    "Infosys": "INFY_NS.csv",
    "HDFC Bank": "HDFCBANK_NS.csv",
    "ICICI Bank": "ICICIBANK_NS.csv",
    "ITC": "ITC_NS.csv",
    "SBI": "SBIN_NS.csv",
    "Wipro": "WIPRO_NS.csv",
    "Bharti Airtel": "BHARTIARTL_NS.csv"
}


def analyze_stock(stock):

    file_path = os.path.join(
        "data",
        "raw",
        STOCKS[stock]
    )

    if not os.path.exists(file_path):
        return None

    data = pd.read_csv(
        file_path,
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
    data = data[data["Close"] > 0].sort_index()

    if len(data) < 60:
        return None

    prices = data["Close"]

    returns = prices.pct_change().dropna()

    # Historical annualized return
    trading_days = len(returns)

    annual_return = (
        (prices.iloc[-1] / prices.iloc[0])
        ** (252 / trading_days) - 1
    ) * 100

    # Annualized volatility
    volatility = returns.std() * np.sqrt(252) * 100

    # Maximum drawdown
    running_peak = prices.cummax()

    drawdown = (
        prices / running_peak - 1
    ) * 100

    max_drawdown = drawdown.min()

    # RSI calculation
    delta = prices.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean()

    avg_loss = loss.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    rsi = 100 - (100 / (1 + rs))

    latest_rsi = rsi.iloc[-1]

    # Moving averages
    sma_20 = prices.rolling(20).mean().iloc[-1]
    sma_50 = prices.rolling(50).mean().iloc[-1]

    latest_price = prices.iloc[-1]

    return {
        "Stock": stock,
        "Current Price": latest_price,
        "Annual Return (%)": annual_return,
        "Volatility (%)": volatility,
        "Maximum Drawdown (%)": max_drawdown,
        "RSI": latest_rsi,
        "SMA 20": sma_20,
        "SMA 50": sma_50
    }


def recommend_stocks(
    selected_stock,
    investment_horizon,
    risk_preference
):

    results = []

    for stock in STOCKS:

        metrics = analyze_stock(stock)

        if metrics is None:
            continue

        annual_return = metrics["Annual Return (%)"]
        volatility = metrics["Volatility (%)"]
        drawdown = abs(metrics["Maximum Drawdown (%)"])

        # Return score
        return_score = np.clip(
            (annual_return + 10) / 30 * 100,
            0,
            100
        )

        # Lower volatility = better risk score
        risk_score = np.clip(
            100 - volatility * 2,
            0,
            100
        )

        # Lower drawdown = better score
        drawdown_score = np.clip(
            100 - drawdown * 2,
            0,
            100
        )

        # Trend score
        if metrics["Current Price"] > metrics["SMA 20"] > metrics["SMA 50"]:
            trend_score = 100

        elif metrics["Current Price"] > metrics["SMA 50"]:
            trend_score = 75

        elif metrics["Current Price"] > metrics["SMA 20"]:
            trend_score = 50

        else:
            trend_score = 25

        # RSI score
        rsi = metrics["RSI"]

        if pd.isna(rsi):
            momentum_score = 50

        elif 40 <= rsi <= 60:
            momentum_score = 100

        elif 30 <= rsi < 40 or 60 < rsi <= 70:
            momentum_score = 75

        else:
            momentum_score = 35

        # Risk preference weights
        if risk_preference == "Low Risk":

            weights = [0.20, 0.40, 0.25, 0.10, 0.05]

        elif risk_preference == "High Risk":

            weights = [0.40, 0.15, 0.10, 0.20, 0.15]

        else:

            weights = [0.30, 0.25, 0.20, 0.15, 0.10]

        score = (
            return_score * weights[0] +
            risk_score * weights[1] +
            drawdown_score * weights[2] +
            trend_score * weights[3] +
            momentum_score * weights[4]
        )

        # Horizon suitability adjustment
        if investment_horizon == "Short-term (1–3 months)":

            if volatility > 35:
                score -= 10

        elif investment_horizon == "Long-term (1–5 years)":

            if volatility < 25:
                score += 5

        metrics["AI Score"] = round(
            np.clip(score, 0, 100), 2
        )

        results.append(metrics)

    recommendations = pd.DataFrame(results)

    if recommendations.empty:
        return recommendations

    recommendations = recommendations.sort_values(
        "AI Score",
        ascending=False
    )

    # Selected stock is excluded from alternatives
    alternatives = recommendations[
        recommendations["Stock"] != selected_stock
    ]

    return alternatives.reset_index(drop=True)
