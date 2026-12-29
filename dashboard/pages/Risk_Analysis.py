import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os

st.set_page_config(
    page_title="Risk Analysis | FinSight AI",
    layout="wide"
)

st.title("⚠️ Risk Analysis Dashboard")
st.write("Evaluate the historical risk associated with Indian stocks.")

# Available stocks
stocks = {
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

# Stock selection
selected_stock = st.selectbox(
    "Select Stock",
    list(stocks.keys())
)

file_path = os.path.join(
    "data",
    "raw",
    stocks[selected_stock]
)

if os.path.exists(file_path):

    data = pd.read_csv(
        file_path,
        index_col=0,
        parse_dates=True
    )

    data["Close"] = pd.to_numeric(
        data["Close"],
        errors="coerce"
    )

    data.dropna(subset=["Close"], inplace=True)
    data = data[data["Close"] > 0].sort_index()

    if len(data) < 2:
        st.error("Not enough historical data for risk analysis.")

    else:

        # Calculate daily returns
        data["Daily_Return"] = data["Close"].pct_change()

        returns = data["Daily_Return"].dropna()

        # 1. Daily volatility
        daily_volatility = returns.std() * 100

        # 2. Annualized volatility
        annual_volatility = (
            returns.std() * np.sqrt(252) * 100
        )

        # 3. Maximum drawdown
        data["Running_Peak"] = data["Close"].cummax()

        data["Drawdown"] = (
            (data["Close"] - data["Running_Peak"])
            / data["Running_Peak"]
        ) * 100

        max_drawdown = data["Drawdown"].min()

        # 4. Historical Value at Risk (95%)
        var_95 = max(
            0,
            -returns.quantile(0.05) * 100
        )

        # 5. Conditional Value at Risk (95%)
        fifth_percentile = returns.quantile(0.05)

        worst_returns = returns[
            returns <= fifth_percentile
        ]

        cvar_95 = max(
            0,
            -worst_returns.mean() * 100
        )

        # 6. Custom Risk Score
        volatility_score = min(
            annual_volatility / 60 * 100,
            100
        )

        drawdown_score = min(
            abs(max_drawdown) / 60 * 100,
            100
        )

        risk_score = (
            0.60 * volatility_score
            + 0.40 * drawdown_score
        )

        risk_score = round(risk_score, 2)

        # Risk classification
        if risk_score < 25:
            risk_category = "Low Risk"
        elif risk_score < 45:
            risk_category = "Moderate Risk"
        elif risk_score < 65:
            risk_category = "High Risk"
        else:
            risk_category = "Very High Risk"

        # Display metrics
        st.subheader(f"{selected_stock} Risk Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Daily Volatility",
            f"{daily_volatility:.2f}%"
        )

        col2.metric(
            "Annualized Volatility",
            f"{annual_volatility:.2f}%"
        )

        col3.metric(
            "Maximum Drawdown",
            f"{max_drawdown:.2f}%"
        )

        col4, col5 = st.columns(2)

        col4.metric(
            "VaR (95%)",
            f"{var_95:.2f}%"
        )

        col5.metric(
            "CVaR (95%)",
            f"{cvar_95:.2f}%"
        )

        # Risk score
        st.divider()

        st.subheader("FinSight AI Risk Score")

        st.metric(
            "Risk Score",
            f"{risk_score}/100"
        )

        st.progress(int(risk_score))

        st.info(f"Risk Classification: {risk_category}")

        st.caption(
            "Custom preliminary score based on 60% annualized "
            "volatility and 40% maximum drawdown. "
            "Higher score indicates higher historical risk."
        )

        # Drawdown chart
        st.subheader("Historical Drawdown Analysis")

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=data.index,
            y=data["Drawdown"],
            mode="lines",
            name="Drawdown",
            fill="tozeroy"
        ))

        fig.update_layout(
            title=f"{selected_stock} - Historical Drawdown",
            xaxis_title="Date",
            yaxis_title="Drawdown (%)",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # Daily return distribution
        st.subheader("Daily Return Distribution")

        histogram = go.Figure()

        histogram.add_trace(go.Histogram(
            x=returns * 100,
            nbinsx=50,
            name="Daily Returns"
        ))

        histogram.update_layout(
            title="Distribution of Daily Returns",
            xaxis_title="Daily Return (%)",
            yaxis_title="Frequency",
            template="plotly_dark"
        )

        st.plotly_chart(
            histogram,
            use_container_width=True
        )

        # Methodology
        with st.expander("Understand Risk Calculations"):

            st.write("**Daily Volatility:** Standard deviation of daily returns.")

            st.write("**Annualized Volatility:** Daily volatility multiplied by the square root of 252 trading days.")

            st.write("**Maximum Drawdown:** Largest percentage decline from a previous running peak.")

            st.write("**VaR (95%):** Historical estimate of the daily loss threshold at the 5th percentile.")

            st.write("**CVaR (95%):** Average loss among observations at or below the 5th percentile.")

else:
    st.error(f"Stock data not found: {file_path}")