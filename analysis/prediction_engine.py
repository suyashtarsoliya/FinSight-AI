import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.impute import SimpleImputer

import os


# ==========================================
# CONFIGURATION
# ==========================================

DATA_PATH = "data/raw"

PREDICTION_DAYS = 21


# ==========================================
# LOAD STOCK DATA
# ==========================================

def load_stock_data(stock_file):

    file_path = os.path.join(DATA_PATH, stock_file)

    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)

    df = pd.read_csv(file_path)

    df.columns = df.columns.str.strip()

    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"])
        df = df.sort_values("Date")

    df = df.drop_duplicates(subset=["Date"])
    df = df.reset_index(drop=True)

    required = ["Open", "High", "Low", "Close", "Volume"]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=required)

    return df


# ==========================================
# FEATURE ENGINEERING
# ==========================================

def create_features(df):

    df = df.copy()

    # Daily returns
    df["Daily_Return"] = df["Close"].pct_change()

    # Moving averages
    df["SMA_5"] = df["Close"].rolling(5).mean()
    df["SMA_10"] = df["Close"].rolling(10).mean()
    df["SMA_20"] = df["Close"].rolling(20).mean()
    df["SMA_50"] = df["Close"].rolling(50).mean()

    # Relative moving averages
    df["Price_SMA_20"] = df["Close"] / df["SMA_20"]
    df["Price_SMA_50"] = df["Close"] / df["SMA_50"]

    # Volatility
    df["Volatility_10"] = (
        df["Daily_Return"].rolling(10).std()
    )

    df["Volatility_20"] = (
        df["Daily_Return"].rolling(20).std()
    )

    # Momentum
    df["Momentum_5"] = df["Close"].pct_change(5)
    df["Momentum_10"] = df["Close"].pct_change(10)
    df["Momentum_20"] = df["Close"].pct_change(20)

    # RSI
    delta = df["Close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    df["RSI"] = 100 - (100 / (1 + rs))

    # Volume changes
    df["Volume_Change"] = df["Volume"].pct_change()

    df["Volume_Avg_20"] = (
        df["Volume"] /
        df["Volume"].rolling(20).mean()
    )

    # High-low price range
    df["Daily_Range"] = (
        df["High"] - df["Low"]
    ) / df["Close"]

    return df


# ==========================================
# CREATE PREDICTION TARGET
# ==========================================

def create_target(df):

    df = df.copy()

    future_price = df["Close"].shift(-PREDICTION_DAYS)

    df["Target_Return"] = (
        future_price / df["Close"]
    ) - 1

    return df


# ==========================================
# TRAIN MODEL
# ==========================================

def train_prediction_model(stock_file):

    df = load_stock_data(stock_file)

    df = create_features(df)

    df = create_target(df)

    features = [
        "Daily_Return",
        "Price_SMA_20",
        "Price_SMA_50",
        "Volatility_10",
        "Volatility_20",
        "Momentum_5",
        "Momentum_10",
        "Momentum_20",
        "RSI",
        "Volume_Change",
        "Volume_Avg_20",
        "Daily_Range"
    ]

    # Historical training data
    # Replace infinite values with NaN
    df = df.replace([np.inf, -np.inf], np.nan)

    # Remove rows where target is unavailable
    dataset = df.dropna(
        subset=["Target_Return"]
    ).copy()

    # Keep rows with at least some valid feature data
    dataset = dataset.dropna(
        subset=features,
        how="all"
    ).copy()

    if len(dataset) < 200:
        raise ValueError(
            "Insufficient historical data for training."
        )

    X = dataset[features]

    y = dataset["Target_Return"]

    # Remove invalid target values
    valid_rows = np.isfinite(y)

    X = X.loc[valid_rows]
    y = y.loc[valid_rows]

    # Chronological split: no random shuffling
    split = int(len(dataset) * 0.80)

    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    # ======================================
    # BASELINE MODEL
    # ======================================

    baseline_prediction = np.full(
        len(y_test),
        y_train.mean()
    )

    baseline_mae = mean_absolute_error(
        y_test,
        baseline_prediction
    )

    # ======================================
    # RANDOM FOREST
    # ======================================

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=8,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )

    imputer = SimpleImputer(strategy="median")

    X_train_processed = imputer.fit_transform(X_train)
    X_test_processed = imputer.transform(X_test)

    model.fit(X_train_processed, y_train)

    test_predictions = model.predict(X_test_processed)

    model_mae = mean_absolute_error(
        y_test,
        test_predictions
    )

    # ======================================
    # RETRAIN ON ALL AVAILABLE LABELLED DATA
    # ======================================

    final_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=8,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )

    final_imputer = SimpleImputer(strategy="median")

    X_processed = final_imputer.fit_transform(X)

    final_model.fit(X_processed, y)

      # ======================================
# FEATURE IMPORTANCE
# ======================================

    importance = pd.DataFrame({
        "Feature": features,
        "Importance": final_model.feature_importances_
    })

    importance = importance.sort_values(
        by="Importance",
        ascending=False
    )

    print("\n========== FEATURE IMPORTANCE ==========")

    print(importance.to_string(index=False))

    # ======================================
    # CURRENT STOCK PREDICTION
    # ======================================

# Clean latest features
    latest_features = (
        df[features]
        .replace([np.inf, -np.inf], np.nan)
        .iloc[[-1]]
)
    if latest_features.isna().any().any():
        raise ValueError(
            "Insufficient data to calculate latest features."
        )

    latest_processed = final_imputer.transform(
        latest_features
    )

    predicted_return = final_model.predict(
        latest_processed
    )[0]

    current_price = df["Close"].iloc[-1]

    predicted_price = (
        current_price * (1 + predicted_return)
    )

    # Empirical error range from held-out residuals
    residuals = y_test.to_numpy() - test_predictions

    lower_error = np.quantile(residuals, 0.10)
    upper_error = np.quantile(residuals, 0.90)

    lower_return = predicted_return + lower_error
    upper_return = predicted_return + upper_error

    lower_price = current_price * (1 + lower_return)
    upper_price = current_price * (1 + upper_return)

    # ======================================
    # RESULTS
    # ======================================

    results = {

        "Current Price": round(current_price, 2),

        "Predicted Return (%)": round(
            predicted_return * 100, 2
        ),

        "Predicted Price": round(
            predicted_price, 2
        ),

        "Lower Price Estimate": round(
            lower_price, 2
        ),

        "Upper Price Estimate": round(
            upper_price, 2
        ),

        "Model MAE (%)": round(
            model_mae * 100, 2
        ),

        "Baseline MAE (%)": round(
            baseline_mae * 100, 2
        ),

        "Prediction Days": PREDICTION_DAYS,

        "Training Samples": len(X_train),

        "Testing Samples": len(X_test)

    }

    return results


# ==========================================
# TESTING
# ==========================================

if __name__ == "__main__":

    stock_file = "RELIANCE_NS.csv"

    results = train_prediction_model(stock_file)

    print("\n========== FINSIGHT AI ==========")

    print("\nSTOCK PREDICTION RESULTS\n")

    for key, value in results.items():

        print(f"{key}: {value}")

    print("\n================================")