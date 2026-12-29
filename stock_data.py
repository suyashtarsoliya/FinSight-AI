import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# Select stock
stock = "RELIANCE.NS"

# Download historical data
data = yf.download(
    stock,
    start="2020-01-01",
    end="2026-01-01",
    interval="1d"
)

# Flatten multi-level columns (removes the extra 'RELIANCE.NS' header row)
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

# Display data
print(data.head())

# Save clean data to CSV
data.to_csv("reliance_stock_data.csv")

# Dataset Analysis
print("\nDataset Information:")
print(data.info())

print("\nDataset Shape:")
print(data.shape)

print("\nColumn Names:")
print(data.columns)

print("\nMissing Values:")
print(data.isnull().sum())

print("\nStatistical Summary:")
print(data.describe())

# Plot Closing Price
plt.figure(figsize=(12, 6))
plt.plot(data.index, data["Close"], label="Close Price (INR)", color="#1f77b4", linewidth=1.5)
plt.title("Reliance Industries (RELIANCE.NS) Closing Price (2020–2026)")
plt.xlabel("Date")
plt.ylabel("Price (INR)")
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()
plt.show()