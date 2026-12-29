import pandas as pd
import numpy as np

# Load stock data
data = pd.read_csv(
    "data/raw/RELIANCE_NS.csv",
    index_col=0,
    parse_dates=True
)

# Calculate daily returns
data["Daily_Return"] = data["Close"].pct_change() * 100

# Average daily returns
average_return = data["Daily_Return"].mean()

# Daily volatility
volatility = data["Daily_Return"].std()

# Monthly returns
monthly_returns = (
    (1 + data["Close"].pct_change())
    .resample("ME")
    .prod() - 1
) * 100

# Annual returns
annual_returns = (
    (1 + data["Close"].pct_change())
    .resample("YE")
    .prod() - 1
) * 100

# Maximum drawdown
data["Cumulative_Max"] = data["Close"].cummax()

data["Drawdown"] = (
    (data["Close"] - data["Cumulative_Max"])
    / data["Cumulative_Max"]
) * 100

max_drawdown = data["Drawdown"].min()

# Display results
print("\n========== RELIANCE STOCK ANALYSIS ==========")

print(f"Average Daily Return: {average_return:.4f}%")
print(f"Daily Volatility: {volatility:.4f}%")
print(f"Maximum Drawdown: {max_drawdown:.2f}%")

print("\nMonthly Returns:")
print(monthly_returns.tail(12))

print("\nAnnual Returns:")
print(annual_returns)
