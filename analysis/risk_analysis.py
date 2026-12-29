import pandas as pd
import numpy as np


def calculate_risk_metrics(data):
    data = data.copy()

    close = data["Close"].dropna()

    if len(close) < 2:
        raise ValueError("Insufficient historical data")

    returns = close.pct_change().dropna()

    # Annualized volatility
    volatility = returns.std() * np.sqrt(252) * 100

    # Maximum drawdown
    cumulative_max = close.cummax()
    drawdown = (close - cumulative_max) / cumulative_max * 100
    max_drawdown = drawdown.min()

    # Annualized Sharpe ratio (risk-free rate assumed 0%)
    sharpe_ratio = (
        returns.mean() / returns.std() * np.sqrt(252)
        if returns.std() != 0 else 0
    )

    # Value at Risk (95% confidence)
    var_95 = np.percentile(returns, 5) * 100

    # Average daily return
    average_return = returns.mean() * 100

    # Risk classification
    if volatility < 20:
        risk_level = "Low"
    elif volatility < 35:
        risk_level = "Moderate"
    else:
        risk_level = "High"

    return {
        "latest_price": round(float(close.iloc[-1]), 2),
        "annualized_volatility": round(float(volatility), 2),
        "maximum_drawdown": round(float(max_drawdown), 2),
        "sharpe_ratio": round(float(sharpe_ratio), 2),
        "daily_var_95": round(float(var_95), 2),
        "average_daily_return": round(float(average_return), 4),
        "risk_level": risk_level
    }