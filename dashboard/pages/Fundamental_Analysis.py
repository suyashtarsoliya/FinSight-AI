import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Fundamental Analysis | FinSight AI",
    layout="wide"
)

st.title("🏢 Fundamental Analysis")
st.write(
    "Evaluate the financial health, profitability, "
    "growth and valuation of Indian companies."
)

# Supported stocks
stocks = {
    "Reliance": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "Infosys": "INFY.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "ITC": "ITC.NS",
    "SBI": "SBIN.NS",
    "Wipro": "WIPRO.NS",
    "Bharti Airtel": "BHARTIARTL.NS"
}

selected_stock = st.selectbox(
    "Select Company",
    list(stocks.keys())
)

if st.button("Analyze Company", type="primary"):

    with st.spinner("Fetching financial information..."):

        ticker = yf.Ticker(stocks[selected_stock])

        info = ticker.info

        if not info or not info.get("symbol"):

            st.error("Unable to retrieve company information.")
            st.stop()

        st.subheader(f"📊 {selected_stock}")

        # Company information
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Current Market Price",
            f"₹{info.get('currentPrice', 0):,.2f}"
            if info.get("currentPrice") else "N/A"
        )

        col2.metric(
            "Market Capitalization",
            f"₹{info['marketCap']/1e7:,.2f} Cr"
            if info.get("marketCap") else "N/A"
        )

        col3.metric(
            "Industry",
            info.get("industry", "N/A")
        )

        st.divider()

        # Valuation
        st.subheader("💰 Valuation Metrics")

        col1, col2, col3 = st.columns(3)

        pe = info.get("trailingPE")
        pb = info.get("priceToBook")
        eps = info.get("trailingEps")

        col1.metric(
            "P/E Ratio",
            f"{pe:.2f}" if pe else "N/A"
        )

        col2.metric(
            "Price to Book",
            f"{pb:.2f}" if pb else "N/A"
        )

        col3.metric(
            "EPS",
            f"₹{eps:.2f}" if eps else "N/A"
        )

        st.divider()

        # Profitability
        st.subheader("📈 Profitability")

        col1, col2, col3 = st.columns(3)

        roe = info.get("returnOnEquity")
        profit_margin = info.get("profitMargins")
        operating_margin = info.get("operatingMargins")

        col1.metric(
            "Return on Equity",
            f"{roe*100:.2f}%" if roe is not None else "N/A"
        )

        col2.metric(
            "Profit Margin",
            f"{profit_margin*100:.2f}%"
            if profit_margin is not None else "N/A"
        )

        col3.metric(
            "Operating Margin",
            f"{operating_margin*100:.2f}%"
            if operating_margin is not None else "N/A"
        )

        st.divider()

        # Financial health
        st.subheader("🏦 Financial Health")

        col1, col2, col3 = st.columns(3)

        debt_equity = info.get("debtToEquity")
        current_ratio = info.get("currentRatio")
        dividend_yield = info.get("dividendYield")

        col1.metric(
            "Debt to Equity",
            f"{debt_equity:.2f}" if debt_equity is not None else "N/A"
        )

        col2.metric(
            "Current Ratio",
            f"{current_ratio:.2f}"
            if current_ratio is not None else "N/A"
        )

        col3.metric(
            "Dividend Yield",
            f"{dividend_yield*100:.2f}%"
            if dividend_yield is not None else "N/A"
        )

        st.divider()

        # Growth
        st.subheader("🚀 Business Growth")

        col1, col2 = st.columns(2)

        revenue_growth = info.get("revenueGrowth")
        earnings_growth = info.get("earningsGrowth")

        col1.metric(
            "Revenue Growth",
            f"{revenue_growth*100:.2f}%"
            if revenue_growth is not None else "N/A"
        )

        col2.metric(
            "Earnings Growth",
            f"{earnings_growth*100:.2f}%"
            if earnings_growth is not None else "N/A"
        )

        st.divider()

        # Historical financial statements
        st.subheader("📑 Financial Statements")

        tab1, tab2, tab3 = st.tabs([
            "Income Statement",
            "Balance Sheet",
            "Cash Flow"
        ])

        with tab1:

            income = ticker.financials

            if not income.empty:
                st.dataframe(
                    income,
                    use_container_width=True
                )
            else:
                st.info("Income statement unavailable.")

        with tab2:

            balance = ticker.balance_sheet

            if not balance.empty:
                st.dataframe(
                    balance,
                    use_container_width=True
                )
            else:
                st.info("Balance sheet unavailable.")

        with tab3:

            cashflow = ticker.cashflow

            if not cashflow.empty:
                st.dataframe(
                    cashflow,
                    use_container_width=True
                )
            else:
                st.info("Cash flow statement unavailable.")

        st.divider()

        st.subheader("🤖 FinSight AI Fundamental Insights")

        if roe is not None:

            if roe > 0.15:
                st.success("Strong historical return on equity.")
            elif roe > 0.08:
                st.info("Moderate return on equity.")
            else:
                st.warning("Relatively low return on equity.")

        if debt_equity is not None:

            if debt_equity < 50:
                st.success("Relatively low debt-to-equity ratio.")
            elif debt_equity < 100:
                st.info("Moderate debt-to-equity ratio.")
            else:
                st.warning("Relatively high debt-to-equity ratio.")

        if revenue_growth is not None:

            if revenue_growth > 0:
                st.success("Reported revenue growth is positive.")
            else:
                st.warning("Reported revenue growth is negative.")

        st.caption(
            "Fundamental metrics are retrieved from Yahoo Finance. "
            "Data availability, reporting periods and definitions "
            "may vary. These indicators are not investment advice."
        )
