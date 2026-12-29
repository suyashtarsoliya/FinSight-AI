import requests
import numpy as np
import pandas as pd
import time
import os
import json

BASE_URL = "https://api.mfapi.in/mf"

CACHE_FILE = "data/processed/mutual_fund_schemes.json"


def search_mutual_funds(query):

    if not query or not query.strip():
        return pd.DataFrame()

    try:
        # Create cache directory
        os.makedirs("data/processed", exist_ok=True)

        schemes = []

        # Use cached scheme list if available
        if os.path.exists(CACHE_FILE):

            with open(CACHE_FILE, "r", encoding="utf-8") as file:
                schemes = json.load(file)

        # Otherwise download complete scheme list
        if not schemes:

            print("Downloading complete mutual fund scheme list...")

            response = requests.get(
                BASE_URL,
                headers={"User-Agent": "FinSightAI/1.0"},
                timeout=(15, 90)
            )

            response.raise_for_status()

            schemes = response.json()

            with open(CACHE_FILE, "w", encoding="utf-8") as file:
                json.dump(schemes, file)

        # Filter locally
        query_words = query.lower().split()

        filtered = [
            scheme for scheme in schemes
            if all(
                word in scheme.get("schemeName", "").lower()
                for word in query_words
            )
        ]

        return pd.DataFrame(filtered)

    except (requests.RequestException, ValueError, OSError) as error:

        print("Mutual fund data error:", error)

        return pd.DataFrame()
def check_latest_nav(scheme_code):

    try:
        response = requests.get(
            f"{BASE_URL}/{scheme_code}/latest",
            timeout=(10, 30)
        )

        response.raise_for_status()

        result = response.json()

        if result.get("status") != "SUCCESS":
            return None

        nav_records = result.get("data", [])

        if not nav_records:
            return None

        latest = nav_records[0]

        return {
            "scheme_code": scheme_code,
            "date": pd.to_datetime(
                latest["date"],
                format="%d-%m-%Y"
            ),
            "nav": float(latest["nav"])
        }

    except Exception as error:
        print(f"Latest NAV error for {scheme_code}: {error}")
        return None


def get_mutual_fund_data(scheme_code):
    """
    Fetch complete NAV history and scheme information.
    """

    try:
        response = requests.get(
            f"{BASE_URL}/{scheme_code}",
            timeout=30
        )

        response.raise_for_status()

        result = response.json()

        if result.get("status") != "SUCCESS":
            return None, None

        metadata = result.get("meta", {})
        nav_records = result.get("data", [])

        if not nav_records:
            return metadata, pd.DataFrame()

        df = pd.DataFrame(nav_records)

        df["date"] = pd.to_datetime(
            df["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        df["nav"] = pd.to_numeric(
            df["nav"],
            errors="coerce"
        )

        df.dropna(subset=["date", "nav"], inplace=True)

        df = df[df["nav"] > 0]

        df.sort_values("date", inplace=True)

        df.set_index("date", inplace=True)

        print("\n===== NAV DATA VALIDATION =====")

        print("Total records:", len(df))
        print("First NAV date:", df.index.min())
        print("Last NAV date:", df.index.max())
        print("Latest 5 NAV records:")
        print(df.tail())


        today = pd.Timestamp.today().normalize()

        days_old = (today - df.index.max()).days

        print("NAV data age:", days_old, "days")

        if days_old > 7:
            print("WARNING: NAV data is outdated!")

        return metadata, df

    except requests.RequestException as error:
        print("NAV download error:", error)
        return None, None

    except (ValueError, TypeError) as error:
        print("Data processing error:", error)
        return None, None



def calculate_mutual_fund_metrics(nav_data):

    if nav_data is None or nav_data.empty:
        return None

    nav = nav_data["nav"].dropna().sort_index()

    if len(nav) < 2:
        return None

    latest_nav = nav.iloc[-1]
    latest_date = nav.index[-1]

    metrics = {
        "Latest NAV": round(latest_nav, 4),
        "Latest NAV Date": latest_date.strftime("%d-%m-%Y")
    }

    # Calculate historical returns
    periods = {
        "1 Year Return (%)": 365,
        "3 Year CAGR (%)": 365 * 3,
        "5 Year CAGR (%)": 365 * 5
    }

    for label, days in periods.items():

        target_date = latest_date - pd.Timedelta(days=days)

        historical_nav = nav[nav.index <= target_date]

        if not historical_nav.empty:

            starting_nav = historical_nav.iloc[-1]

            years = days / 365

            if "CAGR" in label:
                result = (
                    (latest_nav / starting_nav) ** (1 / years) - 1
                ) * 100
            else:
                result = (
                    (latest_nav / starting_nav) - 1
                ) * 100

            metrics[label] = round(result, 2)

        else:
            metrics[label] = None

    # Daily NAV returns
    daily_returns = nav.pct_change().dropna()

    # Annualized volatility
    volatility = daily_returns.std() * np.sqrt(252) * 100

    # Maximum drawdown
    running_peak = nav.cummax()

    drawdown = (nav / running_peak) - 1

    max_drawdown = drawdown.min() * 100

    metrics["Annualized Volatility (%)"] = round(volatility, 2)
    metrics["Maximum Drawdown (%)"] = round(max_drawdown, 2)

    return metrics
if __name__ == "__main__":

    print("\n===== FINSIGHT AI MUTUAL FUND RESEARCH =====")

    results = search_mutual_funds("HDFC")

    if not results.empty:

        filtered = results[
            results["schemeName"].str.contains(
                "Direct", case=False, na=False
            )
            &
            results["schemeName"].str.contains(
                "Growth", case=False, na=False
            )
        ]

        if not filtered.empty:

            print("\n===== AVAILABLE SCHEMES =====")

            print(
                filtered[
                    ["schemeCode", "schemeName"]
                ].head(10).to_string(index=False)
            )

            # Select first matching scheme
            # Check latest NAV for available schemes
            print("\n===== CHECKING LATEST NAV =====")

            valid_schemes = []

            for _, row in filtered.iterrows():

                code = int(row["schemeCode"])

                latest = check_latest_nav(code)

                if latest:

                    days_old = (
                        pd.Timestamp.today().normalize() - latest["date"]
                    ).days

                    print(
                        f"{row['schemeName']} | "
                        f"NAV: {latest['nav']} | "
                        f"Date: {latest['date'].date()} | "
                        f"Age: {days_old} days"
                    )

                    if 0 <= days_old <= 7:
                        valid_schemes.append(row)

                if len(valid_schemes) >= 5:
                    break


            if valid_schemes:

                selected = valid_schemes[0]

                scheme_code = int(selected["schemeCode"])
                scheme_name = selected["schemeName"]

                print("\nSelected Fund:", scheme_name)

            else:

                print("\nNo schemes with recent NAV data found.")
                exit()

            print("\nSelected Fund:", scheme_name)

            # Fetch historical NAV
            metadata, nav_data = get_mutual_fund_data(scheme_code)

            if nav_data is not None and not nav_data.empty:

                print("\n===== NAV HISTORY =====")
                print(nav_data.tail())

                # Calculate metrics
                metrics = calculate_mutual_fund_metrics(nav_data)

                print("\n===== PERFORMANCE ANALYSIS =====")

                for key, value in metrics.items():
                    print(f"{key}: {value}")

            else:
                print("Unable to fetch NAV history.")

        else:
            print("No Direct Growth schemes found.")

    else:
        print("Unable to retrieve mutual funds.")