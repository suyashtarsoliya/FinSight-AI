import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os

st.set_page_config(
    page_title="FinSight AI",
    layout="wide"
)

st.title("📈 FinSight AI")
st.subheader("Indian Stock Market Analysis Platform")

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
selected_stock = st.sidebar.selectbox(
    "Select a Stock",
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

    st.header(f"{selected_stock} Analysis")

    # Key metrics
    col1, col2, col3 = st.columns(3)

    latest_price = data["Close"].iloc[-1]

    daily_return = data["Close"].pct_change() * 100

    volatility = daily_return.std()

    col1.metric("Latest Price", f"₹{latest_price:.2f}")

    col2.metric(
        "Average Daily Return",
        f"{daily_return.mean():.2f}%"
    )

    col3.metric(
        "Daily Volatility",
        f"{volatility:.2f}%"
    )

    # Historical price chart
    st.subheader("Historical Stock Price")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=data.index,
        y=data["Close"],
        mode="lines",
        name="Closing Price"
    ))

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Price (INR)",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Stock data
    with st.expander("View Historical Data"):
        st.dataframe(data.tail(20))

else:
    st.error("Stock data file not found!")