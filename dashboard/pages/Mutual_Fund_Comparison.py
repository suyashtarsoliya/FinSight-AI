import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime
import re

from analysis.mutual_fund_analysis import (
    search_mutual_funds,
    get_mutual_fund_data
)

st.set_page_config(
    page_title="Mutual Fund Comparison | FinSight AI",
    layout="wide"
)

st.title("📊 Mutual Fund Comparison")
st.write(
    "Compare mutual funds based on historical returns, "
    "risk, volatility and risk-adjusted performance."
)

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data(ttl=3600)
def search_funds(query):
    return search_mutual_funds(query)


@st.cache_data(ttl=3600)
def load_fund_data(scheme_code):
    return get_mutual_fund_data(scheme_code)


# --------------------------------------------------
# CATEGORY DETECTION
# --------------------------------------------------

def detect_category(name):

    name = name.lower()

    categories = [
        "large cap",
        "mid cap",
        "small cap",
        "flexi cap",
        "multi cap",
        "focused",
        "elss",
        "index",
        "liquid",
        "debt",
        "balanced advantage",
        "aggressive hybrid",
        "arbitrage"
    ]

    for category in categories:
        if category in name:
            return category.title()

    return "Other / Unclassified"


# --------------------------------------------------
# METRIC CALCULATIONS
# --------------------------------------------------

def calculate_metrics(data):

    if data is None or data.empty:
        return None

    data = data.copy()

    if "nav" not in data.columns:
        return None

    data["nav"] = pd.to_numeric(
        data["nav"], errors="coerce"
    )

    data = data.dropna(subset=["nav"])
    data = data[data["nav"] > 0]
    data = data.sort_index()

    if len(data) < 2:
        return None

    nav = data["nav"]

    latest_nav = nav.iloc[-1]

    def calculate_cagr(years):

        target_date = nav.index[-1] - pd.DateOffset(
            years=years
        )

        historical = nav[nav.index <= target_date]

        if historical.empty:
            return np.nan

        old_nav = historical.iloc[-1]

        actual_days = (
            nav.index[-1] - historical.index[-1]
        ).days

        if old_nav <= 0 or actual_days <= 0:
            return np.nan

        return (
            (latest_nav / old_nav) **
            (365.25 / actual_days) - 1
        ) * 100

    returns = nav.pct_change().dropna()

    volatility = (
        returns.std() * np.sqrt(252) * 100
    )

    running_max = nav.cummax()

    drawdown = (
        (nav - running_max) / running_max
    ) * 100

    max_drawdown = drawdown.min()

    # Sharpe ratio using an assumed 6% annual risk-free rate.
    # This is a simplified historical estimate.
    daily_rf = 0.06 / 252

    excess_returns = returns - daily_rf

    if returns.std() != 0:
        sharpe = (
            excess_returns.mean() /
            returns.std()
        ) * np.sqrt(252)
    else:
        sharpe = np.nan

    return {
        "Latest NAV": latest_nav,
        "NAV Date": nav.index[-1].date(),
        "1Y Return (%)": calculate_cagr(1),
        "3Y CAGR (%)": calculate_cagr(3),
        "5Y CAGR (%)": calculate_cagr(5),
        "Annualized Volatility (%)": volatility,
        "Maximum Drawdown (%)": max_drawdown,
        "Sharpe Ratio": sharpe
    }


# --------------------------------------------------
# SEARCH FUNDS
# --------------------------------------------------

st.subheader("🔍 Find Mutual Funds")

query = st.text_input(
    "Search mutual funds",
    placeholder="Example: HDFC, SBI, ICICI, Axis"
)

if query:

    with st.spinner("Searching mutual funds..."):

        try:
            search_results = search_funds(query)

            if search_results is None or search_results.empty:
                st.warning("No mutual funds found.")
                st.stop()

            # Direct Growth schemes only
            filtered = search_results[
                search_results["schemeName"].str.contains(
                    "Direct", case=False, na=False
                )
                &
                search_results["schemeName"].str.contains(
                    "Growth", case=False, na=False
                )
            ].copy()

            if filtered.empty:
                st.warning(
                    "No Direct Growth funds found for this search."
                )
                st.stop()

            filtered["Category"] = filtered[
                "schemeName"
            ].apply(detect_category)

            filtered["Display"] = (
                filtered["schemeName"]
                + " | "
                + filtered["Category"]
            )

            st.success(
                f"Found {len(filtered)} matching Direct Growth schemes."
            )

            selected_funds = st.multiselect(
                "Select 2 to 4 mutual funds",
                options=filtered["Display"].tolist(),
                max_selections=4
            )

            if len(selected_funds) < 2:
                st.info(
                    "Select at least two mutual funds to compare."
                )

            elif st.button(
                "Compare Mutual Funds",
                type="primary"
            ):

                selected_rows = filtered[
                    filtered["Display"].isin(selected_funds)
                ]

                categories = selected_rows[
                    "Category"
                ].unique()

                if len(categories) > 1:
                    st.warning(
                        "You have selected funds from different "
                        "categories. Their risk and return profiles "
                        "may not be directly comparable."
                    )

                comparison_data = {}
                metrics_list = []

                progress = st.progress(0)

                for i, (_, fund) in enumerate(
                    selected_rows.iterrows()
                ):

                    scheme_code = str(fund["schemeCode"])
                    scheme_name = fund["schemeName"]

                    try:

                        with st.spinner(
                            f"Loading {scheme_name}..."
                        ):

                            metadata, nav_data = load_fund_data(scheme_code)

                            if nav_data is None or nav_data.empty:
                                continue

                        metrics = calculate_metrics(nav_data)

                        if metrics is None:
                            continue

                        metrics["Fund Name"] = scheme_name
                        metrics["Category"] = fund["Category"]

                        comparison_data[scheme_name] = (
                            nav_data.copy()
                        )

                        metrics_list.append(metrics)

                    except Exception as e:
                        st.warning(
                            f"Could not load {scheme_name}: {e}"
                        )

                    progress.progress(
                        (i + 1) / len(selected_rows)
                    )

                if len(metrics_list) < 2:
                    st.error(
                        "Unable to load enough funds for comparison. "
                        "Please try again."
                    )
                    st.stop()

                # --------------------------------------------------
                # COMPARISON TABLE
                # --------------------------------------------------

                st.divider()
                st.subheader("📋 Performance Comparison")

                comparison_df = pd.DataFrame(metrics_list)

                comparison_df = comparison_df.set_index(
                    "Fund Name"
                )

                st.dataframe(
                    comparison_df.style.format({
                        "Latest NAV": "{:.3f}",
                        "1Y Return (%)": "{:.2f}%",
                        "3Y CAGR (%)": "{:.2f}%",
                        "5Y CAGR (%)": "{:.2f}%",
                        "Annualized Volatility (%)": "{:.2f}%",
                        "Maximum Drawdown (%)": "{:.2f}%",
                        "Sharpe Ratio": "{:.2f}"
                    }, na_rep="N/A"),
                    use_container_width=True
                )

                # --------------------------------------------------
                # NORMALIZED NAV GROWTH
                # --------------------------------------------------

                st.divider()
                st.subheader("📈 Historical Growth Comparison")

                normalized_data = []

                for fund_name, nav_data in comparison_data.items():

                    nav = nav_data["nav"].dropna()
                    nav = nav[nav > 0].sort_index()

                    if nav.empty:
                        continue

                    normalized = (
                        nav / nav.iloc[0]
                    ) * 100

                    for date, value in normalized.items():

                        normalized_data.append({
                            "Date": date,
                            "Fund": fund_name,
                            "Growth Index": value
                        })

                if normalized_data:

                    chart_df = pd.DataFrame(
                        normalized_data
                    )

                    fig = px.line(
                        chart_df,
                        x="Date",
                        y="Growth Index",
                        color="Fund",
                        title="Normalized NAV Growth (Starting Value = 100)"
                    )

                    fig.update_layout(
                        hovermode="x unified",
                        xaxis_title="Date",
                        yaxis_title="Growth Index"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                # --------------------------------------------------
                # RISK COMPARISON
                # --------------------------------------------------

                st.divider()
                st.subheader("⚖️ Risk Comparison")

                risk_df = comparison_df[
                    [
                        "Annualized Volatility (%)",
                        "Maximum Drawdown (%)"
                    ]
                ].reset_index()

                risk_long = risk_df.melt(
                    id_vars="Fund Name",
                    var_name="Risk Metric",
                    value_name="Value"
                )

                fig = px.bar(
                    risk_long,
                    x="Fund Name",
                    y="Value",
                    color="Risk Metric",
                    barmode="group",
                    title="Historical Risk Metrics"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # --------------------------------------------------
                # AUTOMATED INSIGHTS
                # --------------------------------------------------

                st.divider()
                st.subheader("🤖 FinSight Comparison Insights")

                returns = comparison_df[
                    "3Y CAGR (%)"
                ].dropna()

                if not returns.empty:

                    best_fund = returns.idxmax()

                    st.success(
                        f"Highest historical 3-year CAGR: {best_fund}"
                    )

                volatilities = comparison_df[
                    "Annualized Volatility (%)"
                ].dropna()

                if not volatilities.empty:

                    lowest_risk = volatilities.idxmin()

                    st.info(
                        f"Lowest historical volatility: {lowest_risk}"
                    )

                sharpe_values = comparison_df[
                    "Sharpe Ratio"
                ].dropna()

                if not sharpe_values.empty:

                    best_sharpe = sharpe_values.idxmax()

                    st.info(
                        f"Highest historical Sharpe Ratio: {best_sharpe}"
                    )

                st.caption(
                    "These insights describe historical performance "
                    "only. They do not predict future returns or "
                    "guarantee investment outcomes."
                )

                # --------------------------------------------------
                # DISCLAIMER
                # --------------------------------------------------

                st.warning(
                    """
                    **Important Notes**

                    - Historical performance does not guarantee future returns.
                    - Volatility and maximum drawdown are historical risk measures.
                    - Sharpe Ratio uses an assumed 6% annual risk-free rate.
                    - NAV growth is normalized to 100 for visual comparison.
                    - Funds with different investment categories may not be directly comparable.
                    - Data is obtained through MFAPI, a third-party data source.
                    - This tool is for educational and research purposes.
                    """
                )

        except Exception as e:

            st.error(
                f"Mutual fund comparison error: {e}"
            )

else:

    st.info(
        "Enter a mutual fund company or name to begin comparing funds."
    )