import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os

st.set_page_config(
    page_title="Stock Comparison | FinSight AI",
    layout="wide"
)

st.title("⚖️ Stock Comparison")
st.write("Compare the historical performance and risk of two Indian stocks.")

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

col1, col2 = st.columns(2)

with col1:
    stock1 = st.selectbox(
        "Select First Stock",
        list(stocks.keys()),
        index=0
    )

with col2:
    stock2 = st.selectbox(
        "Select Second Stock",
        list(stocks.keys()),
        index=1
    )

if stock1 == stock2:
    st.warning("Please select two different stocks.")

else:
    path1 = os.path.join("data", "raw", stocks[stock1])
    path2 = os.path.join("data", "raw", stocks[stock2])

    if not os.path.exists(path1):
        st.error(f"Data not found for {stock1}: {path1}")

    elif not os.path.exists(path2):
        st.error(f"Data not found for {stock2}: {path2}")

    else:
        data1 = pd.read_csv(
            path1,
            index_col=0,
            parse_dates=True
        )

        data2 = pd.read_csv(
            path2,
            index_col=0,
            parse_dates=True
        )

        data1["Close"] = pd.to_numeric(
            data1["Close"], errors="coerce"
        )

        data2["Close"] = pd.to_numeric(
            data2["Close"], errors="coerce"
        )

        data1 = data1[["Close"]].dropna()
        data2 = data2[["Close"]].dropna()

        data1 = data1[data1["Close"] > 0]
        data2 = data2[data2["Close"] > 0]

        # Align both stocks on common trading dates
        comparison = pd.concat(
            [
                data1["Close"].rename(stock1),
                data2["Close"].rename(stock2)
            ],
            axis=1,
            join="inner"
        ).dropna()

        if len(comparison) < 2:
            st.error("Not enough common historical data to compare these stocks.")

        else:
            # Normalize both stocks to a base value of 100
            normalized = (
                comparison / comparison.iloc[0]
            ) * 100

            returns = comparison.pct_change().dropna()

            # Calculate performance
            performance1 = (
                normalized[stock1].iloc[-1] - 100
            )

            performance2 = (
                normalized[stock2].iloc[-1] - 100
            )

            # Calculate average daily return
            avg_return1 = returns[stock1].mean() * 100
            avg_return2 = returns[stock2].mean() * 100

            # Calculate annualized volatility
            volatility1 = (
                returns[stock1].std() * np.sqrt(252) * 100
            )

            volatility2 = (
                returns[stock2].std() * np.sqrt(252) * 100
            )

            # Calculate maximum drawdown
            drawdown1 = (
                comparison[stock1]
                / comparison[stock1].cummax() - 1
            ).min() * 100

            drawdown2 = (
                comparison[stock2]
                / comparison[stock2].cummax() - 1
            ).min() * 100

            # Comparison metrics
            st.divider()
            st.subheader("Performance Comparison")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"### {stock1}")
                st.metric(
                    "Latest Price",
                    f"₹{comparison[stock1].iloc[-1]:,.2f}"
                )
                st.metric(
                    "Historical Return",
                    f"{performance1:.2f}%"
                )
                st.metric(
                    "Annualized Volatility",
                    f"{volatility1:.2f}%"
                )
                st.metric(
                    "Maximum Drawdown",
                    f"{drawdown1:.2f}%"
                )

            with col2:
                st.markdown(f"### {stock2}")
                st.metric(
                    "Latest Price",
                    f"₹{comparison[stock2].iloc[-1]:,.2f}"
                )
                st.metric(
                    "Historical Return",
                    f"{performance2:.2f}%"
                )
                st.metric(
                    "Annualized Volatility",
                    f"{volatility2:.2f}%"
                )
                st.metric(
                    "Maximum Drawdown",
                    f"{drawdown2:.2f}%"
                )

            # Normalized performance chart
            st.divider()
            st.subheader("Historical Performance")

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=normalized.index,
                y=normalized[stock1],
                mode="lines",
                name=stock1
            ))

            fig.add_trace(go.Scatter(
                x=normalized.index,
                y=normalized[stock2],
                mode="lines",
                name=stock2
            ))

            fig.update_layout(
                title="Growth of ₹100 Invested in Each Stock",
                xaxis_title="Date",
                yaxis_title="Normalized Value (₹)",
                template="plotly_dark",
                hovermode="x unified"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Risk comparison chart
            st.subheader("Risk Comparison")

            risk_comparison = pd.DataFrame({
                "Stock": [stock1, stock2],
                "Annualized Volatility": [
                    volatility1, volatility2
                ],
                "Maximum Drawdown": [
                    abs(drawdown1), abs(drawdown2)
                ]
            })

            st.dataframe(
                risk_comparison,
                use_container_width=True,
                hide_index=True
            )

            # Automatic historical observation
            st.divider()
            st.subheader("FinSight AI Comparison Insight")

            if performance1 > performance2:
                st.success(
                    f"{stock1} delivered higher historical "
                    f"price performance over the common period."
                )

            elif performance2 > performance1:
                st.success(
                    f"{stock2} delivered higher historical "
                    f"price performance over the common period."
                )

            else:
                st.info("Both stocks delivered equal historical performance.")

            if volatility1 < volatility2:
                st.info(
                    f"{stock1} had lower annualized historical volatility."
                )

            elif volatility2 < volatility1:
                st.info(
                    f"{stock2} had lower annualized historical volatility."
                )

            else:
                st.info("Both stocks had equal annualized volatility.")

            st.caption(
                "Comparison uses adjusted closing prices on common trading "
                "dates. Historical performance and volatility do not "
                "guarantee future results. This comparison does not "
                "include transaction costs or taxes."
            )
