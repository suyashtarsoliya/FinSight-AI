
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os
from ta.momentum import RSIIndicator

st.set_page_config(
    page_title="Technical Analysis | FinSight AI",
    layout="wide"
)

st.title("📊 Technical Analysis")
st.write("Analyze stock trends using technical indicators.")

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

    data.dropna(subset=["Close"], inplace=True)

    # Calculate indicators
    data["SMA_20"] = data["Close"].rolling(window=20).mean()
    data["SMA_50"] = data["Close"].rolling(window=50).mean()

    data["RSI"] = RSIIndicator(
        close=data["Close"],
        window=14
    ).rsi()

    # Latest values
    latest_price = data["Close"].iloc[-1]
    latest_sma20 = data["SMA_20"].iloc[-1]
    latest_sma50 = data["SMA_50"].iloc[-1]
    latest_rsi = data["RSI"].iloc[-1]

    # Metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Latest Price", f"₹{latest_price:.2f}")
    col2.metric("SMA 20", f"₹{latest_sma20:.2f}")
    col3.metric("SMA 50", f"₹{latest_sma50:.2f}")
    col4.metric("RSI 14", f"{latest_rsi:.2f}")

    # RSI interpretation
    st.subheader("RSI Interpretation")

    if latest_rsi > 70:
        st.warning("Potentially Overbought")
    elif latest_rsi < 30:
        st.success("Potentially Oversold")
    else:
        st.info("RSI is in the neutral range")

    # Price and moving averages
    st.subheader("Price and Moving Average Analysis")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=data.index,
        y=data["Close"],
        name="Closing Price",
        mode="lines"
    ))

    fig.add_trace(go.Scatter(
        x=data.index,
        y=data["SMA_20"],
        name="SMA 20",
        mode="lines"
    ))

    fig.add_trace(go.Scatter(
        x=data.index,
        y=data["SMA_50"],
        name="SMA 50",
        mode="lines"
    ))

    fig.update_layout(
        title=f"{selected_stock} - Moving Average Analysis",
        xaxis_title="Date",
        yaxis_title="Price (INR)",
        template="plotly_dark",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    # RSI chart
    st.subheader("Relative Strength Index (RSI)")

    rsi_fig = go.Figure()

    rsi_fig.add_trace(go.Scatter(
        x=data.index,
        y=data["RSI"],
        name="RSI",
        mode="lines"
    ))

    rsi_fig.add_hline(
        y=70,
        line_dash="dash",
        annotation_text="Overbought (70)"
    )

    rsi_fig.add_hline(
        y=30,
        line_dash="dash",
        annotation_text="Oversold (30)"
    )

    rsi_fig.update_layout(
        title="RSI Indicator",
        yaxis_title="RSI Value",
        template="plotly_dark"
    )

    st.plotly_chart(rsi_fig, use_container_width=True)

    # Technical interpretation
    st.subheader("Technical Summary")

    if latest_price > latest_sma20 and latest_price > latest_sma50:
        st.success("Price is above both moving averages.")
    elif latest_price < latest_sma20 and latest_price < latest_sma50:
        st.warning("Price is below both moving averages.")
    else:
        st.info("Price is showing a mixed moving-average trend.")

    # Historical indicator data
    with st.expander("View Technical Indicator Data"):
        st.dataframe(
            data[["Close", "SMA_20", "SMA_50", "RSI"]].tail(20)
        )

else:
    st.error(f"Stock data file not found: {file_path}")