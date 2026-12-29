import pandas as pd
import numpy as np
from pathlib import Path
from fastapi import HTTPException

from analysis.stock_recommendation import recommend_stocks
from analysis.stock_recommendation import STOCKS

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "raw"


def load_stock_data(stock):

    filename = STOCKS.get(stock)

    if not filename:
        raise ValueError(f"Unsupported stock: {stock}")

    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(filename)

    data = pd.read_csv(
        file_path,
        index_col=0,
        parse_dates=True
    )

    data["Close"] = pd.to_numeric(
        data["Close"],
        errors="coerce"
    )

    data = data[["Close"]].dropna()
    data = data[data["Close"] > 0].sort_index()

    return data


def recommend_horizon(data):

    prices = data["Close"]

    if len(prices) < 252:
        return {
            "recommended_horizon": "Insufficient Data",
            "confidence_score": 0,
            "reason": "At least 252 trading days required."
        }

    returns = prices.pct_change().dropna()

    short_return = (
        prices.iloc[-1] / prices.iloc[-63] - 1
    ) * 100

    medium_return = (
        prices.iloc[-1] / prices.iloc[-126] - 1
    ) * 100

    long_return = (
        prices.iloc[-1] / prices.iloc[-252] - 1
    ) * 100

    volatility = returns.std() * np.sqrt(252) * 100

    drawdown = (
        prices / prices.cummax() - 1
    ) * 100

    max_drawdown = abs(drawdown.min())

    sma_200 = prices.rolling(200).mean().iloc[-1]
    current_price = prices.iloc[-1]

    scores = {
        "Short-term (1–3 months)": (
            50 + short_return * 0.8
            - volatility * 0.25
            - max_drawdown * 0.15
        ),

        "Medium-term (3–12 months)": (
            50 + medium_return * 0.6
            - volatility * 0.20
            - max_drawdown * 0.10
        ),

        "Long-term (1–5 years)": (
            50 + long_return * 0.4
            - volatility * 0.15
            - max_drawdown * 0.10
        )
    }

    if current_price > sma_200:
        scores["Long-term (1–5 years)"] += 10
        scores["Medium-term (3–12 months)"] += 5
    else:
        scores["Long-term (1–5 years)"] -= 10
        scores["Medium-term (3–12 months)"] -= 5

    recommended = max(scores, key=scores.get)

    reasons = {
        "Short-term (1–3 months)": "Recent price momentum and short-term performance.",
        "Medium-term (3–12 months)": "Medium-term historical returns and risk balance.",
        "Long-term (1–5 years)": "Long-term historical performance and price trend."
    }

    return {
        "recommended_horizon": recommended,
        "confidence_score": round(
            float(np.clip(scores[recommended], 0, 100)), 2
        ),
        "reason": reasons[recommended]
    }


def analyze_portfolio(holdings):

    portfolio = []
    forecasts = []
    historical_prices = {}

    for holding in holdings:

        stock = holding.stock
        amount = holding.investment_amount

        try:
            data = load_stock_data(stock)
        except (ValueError, FileNotFoundError) as error:
            raise HTTPException(404, str(error))

        if len(data) < 60:
            raise HTTPException(
                400,
                f"Insufficient historical data for {stock}"
            )

        current_price = float(data["Close"].iloc[-1])

        quantity = int(amount // current_price)

        if quantity < 1:
            raise HTTPException(
                400,
                f"Investment amount is insufficient for one share of {stock}"
            )

        invested = quantity * current_price
        remaining_cash = amount - invested

        daily_returns = np.log(
            data["Close"] / data["Close"].shift(1)
        ).dropna()

        horizon = holding.investment_horizon

        forecast_days = {
            "Short-term (1–3 months)": 63,
            "Medium-term (3–12 months)": 126,
            "Long-term (1–5 years)": 252
        }.get(horizon)

        if forecast_days is None:
            raise HTTPException(400, "Invalid investment horizon")

        daily_mean = daily_returns.mean()
        daily_volatility = daily_returns.std()

        expected_return = (
            np.exp(daily_mean * forecast_days) - 1
        ) * 100

        uncertainty = (
            1.645 * daily_volatility * np.sqrt(forecast_days)
        )

        bearish_return = (
            np.exp(daily_mean * forecast_days - uncertainty) - 1
        ) * 100

        bullish_return = (
            np.exp(daily_mean * forecast_days + uncertainty) - 1
        ) * 100

        bearish_price = current_price * (1 + bearish_return / 100)
        expected_price = current_price * (1 + expected_return / 100)
        bullish_price = current_price * (1 + bullish_return / 100)

        target_price = current_price * (
            1 + holding.target_return / 100
        )

        stop_loss = current_price * (
            1 - holding.acceptable_loss / 100
        )

        ai_horizon = recommend_horizon(data)

        annualized_volatility = (
            daily_volatility * np.sqrt(252) * 100
        )

        portfolio.append({
            "stock": stock,
            "quantity": quantity,
            "current_price": round(current_price, 2),
            "invested": round(invested, 2),
            "current_value": round(invested, 2),
            "remaining_cash": round(remaining_cash, 2),
            "target_price": round(target_price, 2),
            "stop_loss": round(stop_loss, 2),
            "selected_horizon": horizon,
            "ai_recommended_horizon": ai_horizon["recommended_horizon"],
            "ai_confidence_score": ai_horizon["confidence_score"],
            "ai_reason": ai_horizon["reason"],
            "expected_return": round(float(expected_return), 2),
            "annualized_volatility": round(
                float(annualized_volatility), 2
            )
        })

        forecasts.append({
            "stock": stock,
            "investment": round(invested, 2),
            "bearish_value": round(quantity * bearish_price, 2),
            "expected_value": round(quantity * expected_price, 2),
            "bullish_value": round(quantity * bullish_price, 2),
            "bearish_return": round(float(bearish_return), 2),
            "expected_return": round(float(expected_return), 2),
            "bullish_return": round(float(bullish_return), 2),
            "target_price": round(target_price, 2),
            "stop_loss": round(stop_loss, 2)
        })

        weighted_prices = quantity * data["Close"]

        if stock in historical_prices:
            historical_prices[stock] = (
                historical_prices[stock].add(
                    weighted_prices, fill_value=0
                )
            )
        else:
            historical_prices[stock] = weighted_prices.copy()

    portfolio_df = pd.DataFrame(portfolio)
    forecast_df = pd.DataFrame(forecasts)

    total_invested = float(portfolio_df["invested"].sum())

    total_value = float(portfolio_df["current_value"].sum())

    total_cash = float(portfolio_df["remaining_cash"].sum())

    total_bearish = float(forecast_df["bearish_value"].sum())
    total_expected = float(forecast_df["expected_value"].sum())
    total_bullish = float(forecast_df["bullish_value"].sum())

    # Historical portfolio risk
    historical_df = pd.concat(
        historical_prices,
        axis=1,
        join="inner"
    ).dropna()

    historical_risk = None

    if len(historical_df) >= 2:

        values = historical_df.sum(axis=1)
        returns = values.pct_change().dropna()

        drawdown = (
            values / values.cummax() - 1
        ) * 100

        historical_risk = {
            "annualized_volatility": round(
                float(returns.std() * np.sqrt(252) * 100), 2
            ),
            "maximum_drawdown": round(
                float(drawdown.min()), 2
            )
        }

    # AI stock alternatives
    alternatives = []

    for holding in holdings:

        recommendations = recommend_stocks(
            holding.stock,
            holding.investment_horizon,
            holding.risk_preference
        )

        if recommendations.empty:
            continue

        top = recommendations.head(3).copy()

        top["Affordable Quantity"] = (
            holding.investment_amount // top["Current Price"]
        ).astype(int)

        top["Required Investment"] = (
            top["Affordable Quantity"] * top["Current Price"]
        )

        top = top[top["Affordable Quantity"] > 0]

        alternatives.append({
            "selected_stock": holding.stock,
            "recommendations": top.to_dict(orient="records")
        })

    return {
        "summary": {
            "total_invested": round(total_invested, 2),
            "current_value": round(total_value, 2),
            "remaining_cash": round(total_cash, 2),
            "profit_loss": round(total_value - total_invested, 2),
            "number_of_holdings": len(portfolio)
        },
        "holdings": portfolio,
        "forecasts": forecasts,
        "scenarios": {
            "bearish_value": round(total_bearish, 2),
            "expected_value": round(total_expected, 2),
            "bullish_value": round(total_bullish, 2),
            "bearish_profit": round(total_bearish - total_invested, 2),
            "expected_profit": round(total_expected - total_invested, 2),
            "bullish_profit": round(total_bullish - total_invested, 2)
        },
        "historical_risk": historical_risk,
        "alternatives": alternatives
    }