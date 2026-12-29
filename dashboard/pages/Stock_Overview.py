import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os

st.set_page_config(
    page_title="Stock Overview | FinSight AI",
    layout="wide"
)

st.title("📈 Stock Overview")
st.write("Analyze historical performance of Indian stocks.")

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

# Select stock
selected_stock = st.selectbox(
    "Choose a stock",
    list(stocks.keys())
)

# Load data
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

    if data.empty:
        st.error("No valid stock data available.")

    else:
        latest_price = data["Close"].iloc[-1]
        previous_price = data["Close"].iloc[-2]

        daily_change = (
            (latest_price - previous_price)
            / previous_price
        ) * 100

        average_price = data["Close"].mean()

        daily_returns = data["Close"].pct_change()

        volatility = daily_returns.std() * 100

        # Metrics
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Latest Price",
            f"₹{latest_price:.2f}",
            f"{daily_change:.2f}%"
        )

        col2.metric(
            "Average Price",
            f"₹{average_price:.2f}"
        )

        col3.metric(
            "Daily Volatility",
            f"{volatility:.2f}%"
        )

        col4.metric(
            "Total Records",
            len(data)
        )

        # Historical chart
        st.subheader(f"{selected_stock} - Historical Price")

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
            template="plotly_dark",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # Historical data
        with st.expander("View Historical Data"):
            st.dataframe(data.tail(20))

else:
    st.error(f"Data file not found: {file_path}")