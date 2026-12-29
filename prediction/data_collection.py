import yfinance as yf
import pandas as pd
import os

def collect_stock_data(symbol):

    print(f"\nDownloading data for {symbol}...")

    # Fetch stock data
    stock = yf.Ticker(symbol)

    data = stock.history(period="5y", interval="1d", auto_adjust=True)

    # Check whether data exists
    if data.empty:
        print("No data found!")
        return

    # Handle missing values
    data.dropna(inplace=True)

    # Create directory
    os.makedirs("data/raw", exist_ok=True)

    # Save CSV
    filename = f"data/raw/{symbol.replace('.', '_')}.csv"

    data.to_csv(filename)

    # Display information
    print("\nDownload Successful!")
    print("Stock:", symbol)
    print("Total Records:", len(data))
    print("Columns:", list(data.columns))
    print("Saved At:", filename)

    print("\nFirst 5 Records:")
    print(data.head())


# Main program
if __name__ == "__main__":

    stocks = [
        "RELIANCE.NS",
        "TCS.NS",
        "INFY.NS",
        "HDFCBANK.NS",
        "ICICIBANK.NS",
        "ITC.NS",
        "SBIN.NS",
        "WIPRO.NS",
        "BHARTIARTL.NS",
        "TMPV.NS",
        "TMCV.NS"
    ]
for symbol in stocks:

    try:
        collect_stock_data(symbol)

    except Exception as e:
        print(f"Error downloading {symbol}: {e}")
        continue