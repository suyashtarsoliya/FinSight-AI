import pandas as pd
from fastapi import HTTPException

from analysis.mutual_fund_analysis import (
    search_mutual_funds,
    check_latest_nav,
    get_mutual_fund_data,
    calculate_mutual_fund_metrics
)


def search_funds(query, limit=20):

    results = search_mutual_funds(query)

    if results.empty:
        return []

    results = results.head(limit)

    return [
        {
            "scheme_code": int(row["schemeCode"]),
            "scheme_name": row["schemeName"]
        }
        for _, row in results.iterrows()
    ]


def get_latest_fund_nav(scheme_code):

    result = check_latest_nav(scheme_code)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Latest NAV not available for this mutual fund."
        )

    return {
        "scheme_code": result["scheme_code"],
        "date": result["date"].strftime("%d-%m-%Y"),
        "nav": result["nav"]
    }


def analyze_mutual_fund(scheme_code):

    metadata, nav_data = get_mutual_fund_data(scheme_code)

    if nav_data is None or nav_data.empty:
        raise HTTPException(
            status_code=404,
            detail="Mutual fund NAV history not available."
        )

    metrics = calculate_mutual_fund_metrics(nav_data)

    if metrics is None:
        raise HTTPException(
            status_code=400,
            detail="Insufficient NAV data for analysis."
        )

    history = [
        {
            "date": date.strftime("%Y-%m-%d"),
            "nav": round(float(row["nav"]), 4)
        }
        for date, row in nav_data.iterrows()
    ]

    return {
        "scheme_code": scheme_code,
        "scheme_name": metadata.get("scheme_name"),
        "fund_house": metadata.get("fund_house"),
        "scheme_category": metadata.get("scheme_category"),
        "metrics": metrics,
        "nav_history": history
    }