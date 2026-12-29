import pandas as pd
import plotly.graph_objects as go

# Load data
data = pd.read_csv(
    "data/raw/RELIANCE_NS.csv",
    index_col=0,
    parse_dates=True
)

# Stock Price Chart
fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=data.index,
        y=data["Close"],
        mode="lines",
        name="Reliance Closing Price"
    )
)

fig.update_layout(
    title="Reliance Industries - Historical Stock Price",
    xaxis_title="Date",
    yaxis_title="Stock Price (INR)",
    template="plotly_dark"
)

fig.show()