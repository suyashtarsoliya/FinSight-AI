from analysis.market_features import add_market_features
import pandas as pd
import numpy as np
import os

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)

from sklearn.linear_model import LinearRegression

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from sklearn.metrics import mean_absolute_error


# ==========================================
# CONFIGURATION
# ==========================================

DATA_PATH = "data/raw"

PREDICTION_DAYS = 21

TEST_SIZE = 63

MIN_TRAIN_SIZE = 300

GAP = PREDICTION_DAYS


FEATURES = [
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


# ==========================================
# LOAD DATA
# ==========================================

def load_data(stock_file):

    file_path = os.path.join(DATA_PATH, stock_file)

    df = pd.read_csv(file_path)

    df.columns = df.columns.str.strip()

    df["Date"] = pd.to_datetime(df["Date"])

    df = df.sort_values("Date")

    df = df.drop_duplicates(subset=["Date"])

    df = df.reset_index(drop=True)

    required = [
        "Open", "High", "Low", "Close", "Volume"
    ]

    for col in required:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df = df.dropna(subset=required)

    return df


# ==========================================
# FEATURE ENGINEERING
# ==========================================

def create_features(df):

    df = df.copy()

    df["Daily_Return"] = df["Close"].pct_change()

    df["SMA_20"] = df["Close"].rolling(20).mean()

    df["SMA_50"] = df["Close"].rolling(50).mean()

    df["Price_SMA_20"] = df["Close"] / df["SMA_20"]

    df["Price_SMA_50"] = df["Close"] / df["SMA_50"]

    df["Volatility_10"] = (
        df["Daily_Return"].rolling(10).std()
    )

    df["Volatility_20"] = (
        df["Daily_Return"].rolling(20).std()
    )

    df["Momentum_5"] = df["Close"].pct_change(5)

    df["Momentum_10"] = df["Close"].pct_change(10)

    df["Momentum_20"] = df["Close"].pct_change(20)

    delta = df["Close"].diff()

    gain = delta.clip(lower=0)

    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(14).mean()

    avg_loss = loss.rolling(14).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    df["RSI"] = 100 - (100 / (1 + rs))

    df["Volume_Change"] = df["Volume"].pct_change()

    df["Volume_Avg_20"] = (
        df["Volume"] /
        df["Volume"].rolling(20).mean()
    )

    df["Daily_Range"] = (
        df["High"] - df["Low"]
    ) / df["Close"]

    return df


# ==========================================
# CREATE TARGET
# ==========================================

def create_target(df):

    df = df.copy()

    future_price = df["Close"].shift(
        -PREDICTION_DAYS
    )

    df["Target_Return"] = (
        future_price / df["Close"]
    ) - 1

    return df


# ==========================================
# CREATE MODELS
# ==========================================

def get_models():

    return {

        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=200,
            max_depth=8,
            min_samples_split=10,
            min_samples_leaf=5,
            random_state=42,
            n_jobs=-1
        ),

        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=3,
            min_samples_leaf=5,
            random_state=42
        )

    }


# ==========================================
# WALK-FORWARD VALIDATION
# ==========================================

def compare_models(stock_file):

    df = load_data(stock_file)

    df = create_features(df)

    df = create_target(df)

    df = df.replace(
        [np.inf, -np.inf],
        np.nan
    )

    dataset = df.dropna(
        subset=["Target_Return"]
    ).reset_index(drop=True)

    X = dataset[FEATURES]

    y = dataset["Target_Return"]

    if len(dataset) < MIN_TRAIN_SIZE + GAP + TEST_SIZE:

        raise ValueError(
            "Insufficient data for walk-forward validation."
        )

    models = get_models()

    predictions = {
        name: {"actual": [], "predicted": []}
        for name in models
    }

    baseline_predictions = []

    actual_values = []

    fold = 0

    # First test period begins after initial training data
    test_start = int(len(dataset) * 0.50)

    while test_start < len(dataset):

        test_end = min(
            test_start + TEST_SIZE,
            len(dataset)
        )

        train_end = test_start - GAP

        if train_end < MIN_TRAIN_SIZE:
            break

        X_train = X.iloc[:train_end]

        y_train = y.iloc[:train_end]

        X_test = X.iloc[test_start:test_end]

        y_test = y.iloc[test_start:test_end]

        if len(X_test) == 0:
            break

        fold += 1

        print(f"\nProcessing Fold {fold}...")

        actual_values.extend(y_test.tolist())

        # Baseline prediction
        baseline = np.full(
            len(y_test),
            y_train.mean()
        )

        baseline_predictions.extend(
            baseline.tolist()
        )

        # Train and evaluate models
        for name, model in models.items():

            pipeline = Pipeline([

                (
                    "imputer",
                    SimpleImputer(strategy="median")
                ),

                (
                    "model",
                    model
                )

            ])

            pipeline.fit(X_train, y_train)

            predicted = pipeline.predict(X_test)

            predictions[name]["actual"].extend(
                y_test.tolist()
            )

            predictions[name]["predicted"].extend(
                predicted.tolist()
            )

        test_start = test_end

    # ======================================
    # PERFORMANCE RESULTS
    # ======================================

    results = []

    actual = np.array(actual_values)

    baseline_mae = mean_absolute_error(
        actual,
        baseline_predictions
    )

    results.append({

        "Model": "Baseline",

        "MAE (%)": baseline_mae * 100,

        "Directional Accuracy (%)": np.mean(
            np.sign(actual) ==
            np.sign(baseline_predictions)
        ) * 100

    })

    for name, values in predictions.items():

        actual = np.array(values["actual"])

        predicted = np.array(values["predicted"])

        mae = mean_absolute_error(
            actual,
            predicted
        )

        directional_accuracy = np.mean(
            np.sign(actual) ==
            np.sign(predicted)
        ) * 100

        results.append({

            "Model": name,

            "MAE (%)": mae * 100,

            "Directional Accuracy (%)":
                directional_accuracy

        })

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        "MAE (%)"
    ).reset_index(drop=True)

    print("\n========================================")

    print("FINSIGHT AI - MODEL COMPARISON")

    print("========================================")

    print(
        results_df.round(2).to_string(index=False)
    )

    print("\nTotal Validation Folds:", fold)

    print("\n========================================")

    return results_df


# ==========================================
# TESTING
# ==========================================

if __name__ == "__main__":

    stock_file = "RELIANCE_NS.csv"

    results = compare_models(stock_file)