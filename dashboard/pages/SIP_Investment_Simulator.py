import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from analysis.mutual_fund_analysis import (
    search_mutual_funds,
    get_mutual_fund_data
)

st.set_page_config(
    page_title="SIP Investment Simulator | FinSight AI",
    layout="wide"
)

st.title("💰 SIP Investment Simulator")

st.write(
    "Discover mutual funds, analyze their historical performance "
    "and simulate potential SIP investment outcomes."
)

# --------------------------------------------------
# CACHED DATA FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=3600)
def search_funds(query):
    return search_mutual_funds(query)


@st.cache_data(ttl=3600)
def load_fund_data(scheme_code):
    return get_mutual_fund_data(scheme_code)


# --------------------------------------------------
# FUND METRICS
# --------------------------------------------------

def calculate_fund_metrics(nav_data):

    if nav_data is None or nav_data.empty:
        return None

    data = nav_data.copy()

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

        days = (
            nav.index[-1] - historical.index[-1]
        ).days

        if old_nav <= 0 or days <= 0:
            return np.nan

        return (
            (latest_nav / old_nav) ** (365.25 / days) - 1
        ) * 100

    returns = nav.pct_change().dropna()

    volatility = returns.std() * np.sqrt(252) * 100

    running_max = nav.cummax()

    drawdown = (
        (nav - running_max) / running_max
    ) * 100

    return {
        "Latest NAV": latest_nav,
        "NAV Date": nav.index[-1].date(),
        "1Y Return (%)": calculate_cagr(1),
        "3Y CAGR (%)": calculate_cagr(3),
        "5Y CAGR (%)": calculate_cagr(5),
        "Annualized Volatility (%)": volatility,
        "Maximum Drawdown (%)": drawdown.min()
    }


# --------------------------------------------------
# HISTORICAL SIP SIMULATOR
# --------------------------------------------------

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

    start_date = end_date - pd.DateOffset(
        years=years
    )

    data = data[data.index >= start_date]

    if len(data) < 2:
        return None

    # Monthly SIP investment dates
    investment_dates = pd.date_range(
        start=data.index[0],
        end=data.index[-1],
        freq="MS"
    )

    # Include an initial investment date if needed
    if len(investment_dates) == 0:
        investment_dates = pd.DatetimeIndex([
            data.index[0]
        ])

    total_units = 0
    total_invested = 0

    history = []

    for investment_date in investment_dates:

        # Find first available NAV on or after SIP date
        position = data.index.searchsorted(
            investment_date
        )

        if position >= len(data):
            continue

        actual_date = data.index[position]

        nav = data["nav"].iloc[position]

        if nav <= 0:
            continue

        units = monthly_amount / nav

        total_units += units
        total_invested += monthly_amount

        current_value = (
            total_units * data["nav"].iloc[-1]
        )

        history.append({
            "Investment Date": actual_date,
            "NAV": nav,
            "Monthly Investment": monthly_amount,
            "Units Purchased": units,
            "Total Invested": total_invested,
            "Portfolio Value": current_value
        })

    if not history:
        return None

    history_df = pd.DataFrame(history)

    latest_nav = data["nav"].iloc[-1]

    final_value = total_units * latest_nav

    profit = final_value - total_invested

    return {
        "history": history_df,
        "total_invested": total_invested,
        "final_value": final_value,
        "profit": profit,
        "units": total_units,
        "latest_nav": latest_nav,
        "return_percentage": (
            profit / total_invested * 100
            if total_invested > 0 else 0
        )
    }


# --------------------------------------------------
# FUTURE SIP CALCULATOR
# --------------------------------------------------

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
            * (
                ((1 + monthly_rate) ** months - 1)
                / monthly_rate
            )
            * (1 + monthly_rate)
        )

    return {
        "invested": total_invested,
        "future_value": future_value,
        "profit": future_value - total_invested
    }


# --------------------------------------------------
# STEP 1: FUND SEARCH
# --------------------------------------------------

st.divider()

st.header("1. Choose Your Mutual Fund")

query = st.text_input(
    "Search mutual fund",
    placeholder="Example: SBI, HDFC, ICICI, Axis, Parag Parikh"
)

if not query:

    st.info(
        "Search for a mutual fund to begin your SIP simulation."
    )

    st.stop()


with st.spinner("Searching mutual funds..."):

    try:

        funds = search_funds(query)

    except Exception as e:

        st.error(f"Fund search failed: {e}")
        st.stop()


if funds is None or funds.empty:

    st.warning("No mutual funds found.")
    st.stop()


# Direct Growth filter

filtered_funds = funds[
    funds["schemeName"].str.contains(
        "Direct", case=False, na=False
    )
    &
    funds["schemeName"].str.contains(
        "Growth", case=False, na=False
    )
].copy()


if filtered_funds.empty:

    st.warning(
        "No Direct Growth funds found. Try another search."
    )

    st.stop()


filtered_funds["Display"] = (
    filtered_funds["schemeName"]
)


selected_fund = st.selectbox(
    "Select the mutual fund you want to invest in",
    options=filtered_funds["Display"].tolist()
)


selected_row = filtered_funds[
    filtered_funds["Display"] == selected_fund
].iloc[0]

scheme_code = str(selected_row["schemeCode"])


# --------------------------------------------------
# STEP 2: LOAD SELECTED FUND
# --------------------------------------------------

st.divider()

st.header("2. Analyze Selected Fund")

if st.button(
    "Load Fund & Analyze",
    type="primary"
):

    with st.spinner("Fetching historical NAV data..."):

        try:

            metadata, nav_data = load_fund_data(
                scheme_code
            )

            if nav_data is None or nav_data.empty:

                st.error("Historical NAV data unavailable.")

                st.stop()

            st.session_state["sip_nav_data"] = nav_data
            st.session_state["sip_metadata"] = metadata
            st.session_state["sip_fund_name"] = selected_fund
            st.session_state["sip_scheme_code"] = scheme_code

        except Exception as e:

            st.error(f"Unable to load fund: {e}")

            st.stop()


# --------------------------------------------------
# STEP 3: DISPLAY FUND ANALYSIS
# --------------------------------------------------

if "sip_nav_data" not in st.session_state:

    st.info(
        "Click 'Load Fund & Analyze' to view fund information."
    )

    st.stop()


nav_data = st.session_state["sip_nav_data"]

fund_name = st.session_state["sip_fund_name"]

metrics = calculate_fund_metrics(nav_data)

if metrics is None:

    st.error("Unable to calculate fund metrics.")

    st.stop()


st.success(f"Selected Fund: {fund_name}")

# Data freshness

latest_nav_date = pd.Timestamp(
    metrics["NAV Date"]
)

data_age = (
    pd.Timestamp.today().normalize() - latest_nav_date
).days

if data_age > 7:

    st.warning(
        f"Latest available NAV is {data_age} days old. "
        "Check the data before relying on this analysis."
    )

else:

    st.caption(
        f"Latest available NAV date: {metrics['NAV Date']}"
    )


# Metrics display

st.subheader("Historical Fund Performance")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Latest NAV",
    f"₹{metrics['Latest NAV']:.3f}"
)

c2.metric(
    "1-Year Return",
    f"{metrics['1Y Return (%)']:.2f}%"
    if pd.notna(metrics["1Y Return (%)"])
    else "N/A"
)

c3.metric(
    "3-Year CAGR",
    f"{metrics['3Y CAGR (%)']:.2f}%"
    if pd.notna(metrics["3Y CAGR (%)"])
    else "N/A"
)


c4, c5, c6 = st.columns(3)

c4.metric(
    "5-Year CAGR",
    f"{metrics['5Y CAGR (%)']:.2f}%"
    if pd.notna(metrics["5Y CAGR (%)"])
    else "N/A"
)

c5.metric(
    "Annualized Volatility",
    f"{metrics['Annualized Volatility (%)']:.2f}%"
)

c6.metric(
    "Maximum Drawdown",
    f"{metrics['Maximum Drawdown (%)']:.2f}%"
)


# NAV Chart

st.subheader("Historical NAV Movement")

nav_chart = go.Figure()

nav_chart.add_trace(
    go.Scatter(
        x=nav_data.index,
        y=nav_data["nav"],
        mode="lines",
        name="NAV"
    )
)

nav_chart.update_layout(
    xaxis_title="Date",
    yaxis_title="NAV (₹)",
    hovermode="x unified"
)

st.plotly_chart(
    nav_chart,
    use_container_width=True
)


# --------------------------------------------------
# STEP 4: SIP CONFIGURATION
# --------------------------------------------------

st.divider()

st.header("3. Configure Your SIP")

col1, col2 = st.columns(2)

with col1:

    monthly_amount = st.number_input(
        "Monthly SIP Amount (₹)",
        min_value=500,
        max_value=1000000,
        value=5000,
        step=500
    )

with col2:

    sip_years = st.selectbox(
        "Investment Duration",
        [1, 2, 3, 5, 7, 10, 15, 20],
        index=3
    )


# Suggest an expected return based on historical 3Y CAGR

historical_cagr = metrics["3Y CAGR (%)"]

if pd.notna(historical_cagr):

    suggested_return = float(
        np.clip(historical_cagr, 0, 50)
    )

else:

    suggested_return = 12.0


st.caption(
    f"Suggested starting assumption: {suggested_return:.2f}% "
    "based on historical 3-year CAGR, where available. "
    "This is not a forecast."
)

expected_return = st.number_input(
    "Assumed Annual Return (%)",
    min_value=0.0,
    max_value=50.0,
    value=round(suggested_return, 2),
    step=0.5
)


# --------------------------------------------------
# STEP 5: HISTORICAL SIP SIMULATION
# --------------------------------------------------

st.divider()

st.header("4. Historical SIP Simulation")

st.write(
    "See how regular monthly investments would have performed "
    "using the selected fund's historical NAV."
)

available_years = (
    nav_data.index[-1] - nav_data.index[0]
).days / 365.25

max_history = min(
    10,
    int(available_years)
)

if max_history < 1:

    st.warning(
        "The fund does not have enough historical data "
        "for a one-year SIP simulation."
    )

else:

    historical_period = st.selectbox(
        "Historical simulation period",
        list(range(1, max_history + 1)),
        index=min(2, max_history - 1)
    )

    if st.button(
        "Run Historical SIP Simulation",
        type="primary"
    ):

        result = simulate_historical_sip(
            nav_data,
            monthly_amount,
            historical_period
        )

        if result is None:

            st.error(
                "Unable to simulate SIP using available NAV data."
            )

        else:

            st.session_state["sip_result"] = result


# Display historical simulation results

if "sip_result" in st.session_state:

    result = st.session_state["sip_result"]

    st.subheader("Historical SIP Results")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Invested",
        f"₹{result['total_invested']:,.2f}"
    )

    c2.metric(
        "Historical Portfolio Value",
        f"₹{result['final_value']:,.2f}"
    )

    c3.metric(
        "Historical Profit / Loss",
        f"₹{result['profit']:,.2f}",
        delta=f"{result['return_percentage']:.2f}%"
    )

    st.metric(
        "Total Units Accumulated",
        f"{result['units']:.4f}"
    )

    history_df = result["history"]

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=history_df["Investment Date"],
            y=history_df["Total Invested"],
            mode="lines",
            name="Total Invested"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=history_df["Investment Date"],
            y=history_df["Portfolio Value"],
            mode="lines",
            name="Historical Portfolio Value"
        )
    )

    fig.update_layout(
        title="Historical SIP Investment Growth",
        xaxis_title="Date",
        yaxis_title="Value (₹)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    with st.expander("View Historical SIP Details"):

        st.dataframe(
            history_df,
            use_container_width=True
        )


# --------------------------------------------------
# STEP 6: FUTURE SCENARIO ANALYSIS
# --------------------------------------------------

st.divider()

st.header("5. Future SIP Scenario Analysis")

st.write(
    "Explore potential future values using three different "
    "assumed annual return rates."
)

scenarios = {
    "Conservative": max(0, expected_return - 4),
    "Moderate": expected_return,
    "Optimistic": min(50, expected_return + 4)
}

scenario_results = []

for scenario, rate in scenarios.items():

    output = calculate_future_sip(
        monthly_amount,
        sip_years,
        rate
    )

    scenario_results.append({
        "Scenario": scenario,
        "Assumed Return (%)": rate,
        "Total Invested (₹)": output["invested"],
        "Estimated Value (₹)": output["future_value"],
        "Estimated Profit (₹)": output["profit"]
    })


scenario_df = pd.DataFrame(scenario_results)

st.dataframe(
    scenario_df.style.format({
        "Assumed Return (%)": "{:.2f}%",
        "Total Invested (₹)": "₹{:,.0f}",
        "Estimated Value (₹)": "₹{:,.0f}",
        "Estimated Profit (₹)": "₹{:,.0f}"
    }),
    use_container_width=True
)


fig = go.Figure()

fig.add_trace(
    go.Bar(
        x=scenario_df["Scenario"],
        y=scenario_df["Estimated Value (₹)"],
        name="Estimated Future Value"
    )
)

fig.update_layout(
    title="Potential Future SIP Value",
    xaxis_title="Scenario",
    yaxis_title="Estimated Value (₹)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# --------------------------------------------------
# STEP 7: FIN SIGHT INSIGHTS
# --------------------------------------------------

st.divider()

st.header("6. FinSight AI Insights")

if pd.notna(metrics["3Y CAGR (%)"]):

    if expected_return > metrics["3Y CAGR (%)"]:

        st.info(
            "Your assumed future return is higher than the fund's "
            "historical 3-year CAGR. This assumption may be optimistic."
        )

    else:

        st.info(
            "Your assumed future return is at or below the fund's "
            "historical 3-year CAGR. Historical performance still "
            "does not guarantee future results."
        )


if metrics["Annualized Volatility (%)"] > 20:

    st.warning(
        "This fund has experienced relatively high historical "
        "NAV volatility."
    )

else:

    st.info(
        "Historical NAV volatility is below 20%. "
        "This is a descriptive measure, not a guarantee of low risk."
    )


if metrics["Maximum Drawdown (%)"] < -30:

    st.warning(
        "The fund has experienced a substantial historical "
        "peak-to-trough decline."
    )


st.write(
    f"""
    **Selected Fund:** {fund_name}

    **Monthly SIP:** ₹{monthly_amount:,.0f}

    **Investment Duration:** {sip_years} years

    **Assumed Annual Return:** {expected_return:.2f}%

    **Historical 3-Year CAGR:** {
        f"{metrics['3Y CAGR (%)']:.2f}%"
        if pd.notna(metrics['3Y CAGR (%)'])
        else "Not available"
    }
    """
)


# --------------------------------------------------
# DISCLAIMER
# --------------------------------------------------

st.divider()

st.warning(
    """
    **Important Disclaimer**

    1. Historical SIP simulation uses actual available NAV observations
       and assumes investments on the first available NAV date on or
       after each monthly investment date.
    2. Historical results are not predictions of future returns.
    3. Future scenarios are mathematical estimates based on assumed
       constant annual returns.
    4. Mutual fund investments are subject to market risks.
    5. Taxes, exit loads and other applicable costs are excluded.
    6. Historical volatility and drawdown do not represent the
       probability of future losses.
    7. This platform is intended for educational and research purposes.
    """
)