import pandas as pd
import numpy as np
from fastapi import HTTPException

from analysis.mutual_fund_analysis import get_mutual_fund_data


def calculate_fund_metrics(nav_data):

    if nav_data is None or nav_data.empty:
        return None

    nav = pd.to_numeric(
        nav_data["nav"], errors="coerce"
    ).dropna().sort_index()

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
        days = (nav.index[-1] - historical.index[-1]).days

        if old_nav <= 0 or days <= 0:
            return None

        return round(
            float(((latest_nav / old_nav) ** (365.25 / days) - 1) * 100),
            2
        )

    returns = nav.pct_change().dropna()

    volatility = returns.std() * np.sqrt(252) * 100

    drawdown = (nav / nav.cummax() - 1) * 100

    return {
        "latest_nav": round(float(latest_nav), 4),
        "nav_date": nav.index[-1].strftime("%Y-%m-%d"),
        "one_year_return": calculate_cagr(1),
        "three_year_cagr": calculate_cagr(3),
        "five_year_cagr": calculate_cagr(5),
        "annualized_volatility": round(float(volatility), 2),
        "maximum_drawdown": round(float(drawdown.min()), 2)
    }


def simulate_historical_sip(nav_data, monthly_amount, years):

    data = nav_data.copy()

    data["nav"] = pd.to_numeric(
        data["nav"], errors="coerce"
    )

    data = data.dropna(subset=["nav"])
    data = data[data["nav"] > 0]
    data = data.sort_index()

    if data.empty:
        return None

    end_date = data.index[-1]

    start_date = end_date - pd.DateOffset(years=years)

    data = data[data.index >= start_date]

    if len(data) < 2:
        return None

    investment_dates = pd.date_range(
        start=data.index[0],
        end=data.index[-1],
        freq="MS"
    )

    if len(investment_dates) == 0:
        investment_dates = pd.DatetimeIndex([data.index[0]])

    total_units = 0.0
    total_invested = 0.0
    history = []

    for investment_date in investment_dates:

        position = data.index.searchsorted(investment_date)

        if position >= len(data):
            continue

        actual_date = data.index[position]
        nav = float(data["nav"].iloc[position])

        if nav <= 0:
            continue

        units = monthly_amount / nav

        total_units += units
        total_invested += monthly_amount

        current_value = total_units * float(data["nav"].iloc[-1])

        history.append({
            "investment_date": actual_date.strftime("%Y-%m-%d"),
            "nav": round(nav, 4),
            "monthly_investment": monthly_amount,
            "units_purchased": round(units, 6),
            "total_invested": round(total_invested, 2),
            "portfolio_value": round(current_value, 2)
        })

    if not history:
        return None

    latest_nav = float(data["nav"].iloc[-1])

    final_value = total_units * latest_nav
    profit = final_value - total_invested

    return {
        "history": history,
        "total_invested": round(total_invested, 2),
        "final_value": round(final_value, 2),
        "profit": round(profit, 2),
        "units": round(total_units, 6),
        "latest_nav": round(latest_nav, 4),
        "return_percentage": round(
            profit / total_invested * 100, 2
        ) if total_invested > 0 else 0
    }


def calculate_future_sip(monthly_amount, years, annual_return):

    months = years * 12

    monthly_rate = (
        (1 + annual_return / 100) ** (1 / 12)
    ) - 1

    total_invested = monthly_amount * months

    if monthly_rate == 0:
        future_value = total_invested
    else:
        future_value = (
            monthly_amount
            * (((1 + monthly_rate) ** months - 1) / monthly_rate)
            * (1 + monthly_rate)
        )

    return {
        "invested": round(total_invested, 2),
        "future_value": round(future_value, 2),
        "profit": round(future_value - total_invested, 2)
    }


def run_sip_simulation(
    scheme_code,
    monthly_amount,
    years,
    expected_return,
    historical_period
):

    metadata, nav_data = get_mutual_fund_data(scheme_code)

    if nav_data is None or nav_data.empty:
        raise HTTPException(
            status_code=404,
            detail="Mutual fund NAV history unavailable."
        )

    metrics = calculate_fund_metrics(nav_data)

    if metrics is None:
        raise HTTPException(
            status_code=400,
            detail="Insufficient NAV data."
        )

    available_years = (
        nav_data.index[-1] - nav_data.index[0]
    ).days / 365.25

    if historical_period > min(10, int(available_years)):
        raise HTTPException(
            status_code=400,
            detail="Insufficient NAV history for the selected historical period."
        )

    historical_result = simulate_historical_sip(
        nav_data,
        monthly_amount,
        historical_period
    )

    if historical_result is None:
        raise HTTPException(
            status_code=400,
            detail="Unable to simulate historical SIP."
        )

    historical_cagr = metrics["three_year_cagr"]

    suggested_return = (
        float(np.clip(historical_cagr, 0, 50))
        if historical_cagr is not None
        else 12.0
    )

    scenarios = {
        "Conservative": max(0, expected_return - 4),
        "Moderate": expected_return,
        "Optimistic": min(50, expected_return + 4)
    }

    scenario_results = []

    for scenario, rate in scenarios.items():

        result = calculate_future_sip(
            monthly_amount,
            years,
            rate
        )

        scenario_results.append({
            "scenario": scenario,
            "assumed_return": rate,
            "total_invested": result["invested"],
            "estimated_value": result["future_value"],
            "estimated_profit": result["profit"]
        })

    insights = []

    if historical_cagr is not None:

        if expected_return > historical_cagr:
            insights.append(
                "Your assumed return is higher than the historical 3-year CAGR. This assumption may be optimistic."
            )
        else:
            insights.append(
                "Your assumed return is at or below the historical 3-year CAGR. Historical performance does not guarantee future results."
            )

    if metrics["annualized_volatility"] > 20:
        insights.append(
            "This fund has experienced relatively high historical NAV volatility."
        )
    else:
        insights.append(
            "Historical NAV volatility is below 20%. This does not guarantee low future risk."
        )

    if metrics["maximum_drawdown"] < -30:
        insights.append(
            "The fund has experienced a substantial historical peak-to-trough decline."
        )

    return {
        "fund": {
            "scheme_code": scheme_code,
            "scheme_name": metadata.get("scheme_name"),
            "fund_house": metadata.get("fund_house")
        },
        "fund_metrics": metrics,
        "sip_configuration": {
            "monthly_amount": monthly_amount,
            "duration_years": years,
            "expected_annual_return": expected_return,
            "suggested_annual_return": round(suggested_return, 2),
            "historical_period_years": historical_period
        },
        "historical_simulation": historical_result,
        "future_scenarios": scenario_results,
        "insights": insights,
        "disclaimer": (
            "Historical SIP results are not predictions. "
            "Future values are mathematical estimates based on assumed returns. "
            "Taxes and other costs are excluded."
        )
    }