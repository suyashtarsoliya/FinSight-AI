import pandas as pd
import numpy as np
from fastapi import HTTPException

from analysis.mutual_fund_analysis import get_mutual_fund_data


def detect_category(name):
    name = name.lower()

    categories = [
        "large cap", "mid cap", "small cap",
        "flexi cap", "multi cap", "focused",
        "elss", "index", "liquid", "debt",
        "balanced advantage", "aggressive hybrid",
        "arbitrage"
    ]

    for category in categories:
        if category in name:
            return category.title()

    return "Other / Unclassified"


def calculate_metrics(data):

    if data is None or data.empty or "nav" not in data.columns:
        return None

    nav = pd.to_numeric(data["nav"], errors="coerce")
    nav = nav.dropna().sort_index()
    nav = nav[nav > 0]

    if len(nav) < 2:
        return None

    latest_nav = nav.iloc[-1]

    def calculate_cagr(years):

        target_date = nav.index[-1] - pd.DateOffset(years=years)
        historical = nav[nav.index <= target_date]

        if historical.empty:
            return None

        old_nav = historical.iloc[-1]

        actual_days = (
            nav.index[-1] - historical.index[-1]
        ).days

        if old_nav <= 0 or actual_days <= 0:
            return None

        return float(
            ((latest_nav / old_nav) ** (365.25 / actual_days) - 1) * 100
        )

    returns = nav.pct_change().dropna()

    volatility = returns.std() * np.sqrt(252) * 100

    running_max = nav.cummax()
    drawdown = (nav - running_max) / running_max * 100
    max_drawdown = drawdown.min()

    daily_rf = 0.06 / 252
    excess_returns = returns - daily_rf

    sharpe = (
        excess_returns.mean() / returns.std() * np.sqrt(252)
        if returns.std() != 0 else None
    )

    return {
        "Latest NAV": round(float(latest_nav), 4),
        "NAV Date": nav.index[-1].strftime("%Y-%m-%d"),
        "1Y Return (%)": calculate_cagr(1),
        "3Y CAGR (%)": calculate_cagr(3),
        "5Y CAGR (%)": calculate_cagr(5),
        "Annualized Volatility (%)": round(float(volatility), 2),
        "Maximum Drawdown (%)": round(float(max_drawdown), 2),
        "Sharpe Ratio": round(float(sharpe), 2) if sharpe is not None else None
    }


def compare_mutual_funds(scheme_codes):

    comparison = []
    growth_data = []
    categories = []

    for code in scheme_codes:

        metadata, nav_data = get_mutual_fund_data(code)

        if nav_data is None or nav_data.empty:
            continue

        metrics = calculate_metrics(nav_data)

        if metrics is None:
            continue

        scheme_name = metadata.get("scheme_name", str(code))
        category = detect_category(scheme_name)

        metrics["scheme_code"] = code
        metrics["fund_name"] = scheme_name
        metrics["category"] = category

        comparison.append(metrics)
        categories.append(category)

        nav = nav_data["nav"].dropna()
        nav = nav[nav > 0].sort_index()

        if not nav.empty:

            base_nav = nav.iloc[0]

            for date, value in nav.items():

                growth_data.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "fund_name": scheme_name,
                    "growth_index": round(float(value / base_nav * 100), 4)
                })

    if len(comparison) < 2:
        raise HTTPException(
            status_code=400,
            detail="Unable to load at least two valid mutual funds."
        )

    best_cagr = max(
        [x for x in comparison if x["3Y CAGR (%)"] is not None],
        key=lambda x: x["3Y CAGR (%)"],
        default=None
    )

    lowest_risk = min(
        comparison,
        key=lambda x: x["Annualized Volatility (%)"]
    )

    best_sharpe = max(
        [x for x in comparison if x["Sharpe Ratio"] is not None],
        key=lambda x: x["Sharpe Ratio"],
        default=None
    )

    return {
        "number_of_funds": len(comparison),
        "different_categories_warning": len(set(categories)) > 1,
        "comparison": comparison,
        "historical_growth": growth_data,
        "insights": {
            "highest_3y_cagr": best_cagr["fund_name"] if best_cagr else None,
            "lowest_volatility": lowest_risk["fund_name"],
            "highest_sharpe_ratio": best_sharpe["fund_name"] if best_sharpe else None
        },
        "disclaimer": "Historical performance does not guarantee future returns. This analysis is for educational and research purposes."
    }
