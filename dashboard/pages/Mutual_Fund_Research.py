import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from analysis.mutual_fund_analysis import (
    search_mutual_funds,
    get_mutual_fund_data,
    calculate_mutual_fund_metrics
)


st.set_page_config(
    page_title="Mutual Fund Research | FinSight AI",
    page_icon="📊",
    layout="wide"
)


# ==========================================
# PAGE HEADER
# ==========================================

st.title("📊 Mutual Fund Research")

st.write(
    "Research Indian mutual funds, analyse historical performance "
    "and understand investment risks."
)

st.divider()


# ==========================================
# CACHED DATA FUNCTIONS
# ==========================================

@st.cache_data(ttl=3600, show_spinner=False)
def load_fund_search(query):

    return search_mutual_funds(query)


@st.cache_data(ttl=3600, show_spinner=False)
def load_fund_history(scheme_code):

    return get_mutual_fund_data(scheme_code)


# ==========================================
# FUND SEARCH
# ==========================================

st.subheader("🔍 Search Mutual Funds")

query = st.text_input(
    "Enter Fund House or Mutual Fund Name",
    placeholder="Example: HDFC, SBI, ICICI"
)

if st.button("Search Funds", type="primary"):

    if query.strip():

        with st.spinner("Searching mutual funds..."):

            results = load_fund_search(query)

            st.session_state["fund_results"] = results

    else:

        st.warning("Please enter a mutual fund name.")


# ==========================================
# FILTER SCHEMES
# ==========================================

if "fund_results" in st.session_state:

    results = st.session_state["fund_results"]

    if not results.empty:

        filtered = results[
            results["schemeName"].str.contains(
                "Direct",
                case=False,
                na=False
            )
            &
            results["schemeName"].str.contains(
                "Growth",
                case=False,
                na=False
            )
        ].copy()

        if not filtered.empty:

            st.success(
                f"{len(filtered)} Direct Plan - Growth schemes found."
            )

            selected_fund = st.selectbox(
                "Select Mutual Fund",
                options=filtered["schemeName"].tolist()
            )

            selected_row = filtered[
                filtered["schemeName"] == selected_fund
            ].iloc[0]

            scheme_code = int(selected_row["schemeCode"])

            st.divider()

            # ==================================
            # ANALYZE FUND
            # ==================================

            if st.button(
                "Analyze Mutual Fund",
                type="primary"
            ):

                with st.spinner(
                    "Downloading NAV history and analysing fund..."
                ):

                    metadata, nav_data = load_fund_history(
                        scheme_code
                    )

                    if nav_data is None or nav_data.empty:

                        st.error(
                            "Unable to retrieve historical NAV data."
                        )

                    else:

                        st.session_state["selected_metadata"] = metadata
                        st.session_state["selected_nav"] = nav_data
                        st.session_state["selected_scheme"] = selected_fund

            # ==================================
            # DISPLAY ANALYSIS
            # ==================================

            if (
                "selected_nav" in st.session_state
                and st.session_state.get("selected_scheme") == selected_fund
            ):

                nav_data = st.session_state["selected_nav"]

                metadata = st.session_state["selected_metadata"]

                metrics = calculate_mutual_fund_metrics(nav_data)

                st.divider()

                st.subheader("📌 Fund Information")

                info1, info2, info3 = st.columns(3)

                with info1:
                    st.write("**Fund House**")
                    st.write(metadata.get("fund_house", "N/A"))

                with info2:
                    st.write("**Scheme Category**")
                    st.write(metadata.get("scheme_category", "N/A"))

                with info3:
                    st.write("**Scheme Code**")
                    st.write(scheme_code)

                # ==================================
                # DATA FRESHNESS
                # ==================================

                latest_date = nav_data.index.max()

                days_old = (
                    pd.Timestamp.today().normalize() - latest_date
                ).days

                if days_old > 7:

                    st.warning(
                        f"NAV data may be outdated. "
                        f"Latest available date: {latest_date.date()}"
                    )

                else:

                    st.success(
                        f"NAV data is recent. "
                        f"Latest available date: {latest_date.date()}"
                    )

                # ==================================
                # PERFORMANCE METRICS
                # ==================================

                st.divider()

                st.subheader("📈 Performance Overview")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Latest NAV",
                    f"₹{metrics['Latest NAV']:.3f}"
                )

                col2.metric(
                    "1-Year Return",
                    (
                        f"{metrics['1 Year Return (%)']}%"
                        if metrics["1 Year Return (%)"] is not None
                        else "N/A"
                    )
                )

                col3.metric(
                    "3-Year CAGR",
                    (
                        f"{metrics['3 Year CAGR (%)']}%"
                        if metrics["3 Year CAGR (%)"] is not None
                        else "N/A"
                    )
                )

                col4, col5, col6 = st.columns(3)

                col4.metric(
                    "5-Year CAGR",
                    (
                        f"{metrics['5 Year CAGR (%)']}%"
                        if metrics["5 Year CAGR (%)"] is not None
                        else "N/A"
                    )
                )

                col5.metric(
                    "Annualized Volatility",
                    f"{metrics['Annualized Volatility (%)']}%"
                )

                col6.metric(
                    "Maximum Drawdown",
                    f"{metrics['Maximum Drawdown (%)']}%"
                )

                # ==================================
                # NAV HISTORY CHART
                # ==================================

                st.divider()

                st.subheader("📉 Historical NAV Performance")

                chart_data = nav_data.reset_index()

                fig = px.line(
                    chart_data,
                    x="date",
                    y="nav",
                    title="Historical Mutual Fund NAV",
                    labels={
                        "date": "Date",
                        "nav": "NAV (₹)"
                    }
                )

                fig.update_layout(
                    hovermode="x unified",
                    height=450
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # ==================================
                # NAV DATA TABLE
                # ==================================

                with st.expander("View Historical NAV Data"):

                    st.dataframe(
                        nav_data.sort_index(ascending=False),
                        use_container_width=True
                    )

                # ==================================
                # RISK ANALYSIS
                # ==================================

                st.divider()

                st.subheader("⚠️ Risk Analysis")

                returns = nav_data["nav"].pct_change().dropna()

                running_peak = nav_data["nav"].cummax()

                drawdown = (
                    nav_data["nav"] / running_peak - 1
                ) * 100

                risk_col1, risk_col2 = st.columns(2)

                with risk_col1:

                    st.write("**NAV Return Distribution**")

                    fig_returns = px.histogram(
                        returns * 100,
                        nbins=50,
                        labels={
                            "value": "Daily NAV Return (%)"
                        },
                        title="Daily Return Distribution"
                    )

                    st.plotly_chart(
                        fig_returns,
                        use_container_width=True
                    )

                with risk_col2:

                    st.write("**Historical Drawdown**")

                    fig_drawdown = go.Figure()

                    fig_drawdown.add_trace(
                        go.Scatter(
                            x=drawdown.index,
                            y=drawdown.values,
                            mode="lines",
                            name="Drawdown"
                        )
                    )

                    fig_drawdown.update_layout(
                        title="Historical NAV Drawdown",
                        xaxis_title="Date",
                        yaxis_title="Drawdown (%)",
                        height=400
                    )

                    st.plotly_chart(
                        fig_drawdown,
                        use_container_width=True
                    )

                # ==================================
                # DISCLAIMER
                # ==================================

                st.divider()

                st.caption(
                    "Disclaimer: FinSight AI provides historical "
                    "investment research and statistical analysis "
                    "for educational purposes. Historical performance "
                    "does not guarantee future returns. This is not "
                    "personalized investment advice."
                )

        else:

            st.warning(
                "No Direct Plan - Growth schemes found. "
                "Try another fund house."
            )

    else:

        st.warning("No matching mutual funds found.")