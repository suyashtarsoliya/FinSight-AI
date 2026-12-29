import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

from analysis.stock_recommendation import recommend_stocks


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Portfolio Analysis | FinSight AI",
    layout="wide"
)

st.title("💼 Portfolio Analysis")

st.write(
    "Analyze investments, evaluate historical risk "
    "and explore potential future returns."
)


# --------------------------------------------------
# AVAILABLE STOCKS
# --------------------------------------------------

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


# --------------------------------------------------
# LOAD STOCK DATA
# --------------------------------------------------

def load_stock_data(stock):

    file_path = os.path.join(
        "data",
        "raw",
        stocks[stock]
    )

    if not os.path.exists(file_path):
        return None

    data = pd.read_csv(
        file_path,
        index_col=0,
        parse_dates=True
    )

    if "Close" not in data.columns:
        return None

    data["Close"] = pd.to_numeric(
        data["Close"],
        errors="coerce"
    )

    data = data[["Close"]].dropna()

    data = data[data["Close"] > 0]

    data = data.sort_index()

    if data.empty:
        return None

    return data


# --------------------------------------------------
# AI INVESTMENT HORIZON RECOMMENDATION
# --------------------------------------------------

def recommend_investment_horizon(data):

    prices = data["Close"].dropna()

    if len(prices) < 252:

        return {
            "Recommended Horizon": "Insufficient Data",
            "AI Confidence Score": 0,
            "Reason": (
                "At least 252 trading days of data "
                "are required."
            )
        }

    returns = prices.pct_change().dropna()

    # Historical returns

    short_return = (
        prices.iloc[-1] / prices.iloc[-63] - 1
    ) * 100

    medium_return = (
        prices.iloc[-1] / prices.iloc[-126] - 1
    ) * 100

    long_return = (
        prices.iloc[-1] / prices.iloc[-252] - 1
    ) * 100

    # Risk analysis

    volatility = (
        returns.std() * np.sqrt(252) * 100
    )

    running_peak = prices.cummax()

    drawdown = (
        prices / running_peak - 1
    ) * 100

    max_drawdown = abs(drawdown.min())

    # Long-term trend

    sma_200 = prices.rolling(200).mean().iloc[-1]

    current_price = prices.iloc[-1]

    # Horizon scoring

    short_score = (
        50
        + short_return * 0.8
        - volatility * 0.25
        - max_drawdown * 0.15
    )

    medium_score = (
        50
        + medium_return * 0.6
        - volatility * 0.20
        - max_drawdown * 0.10
    )

    long_score = (
        50
        + long_return * 0.4
        - volatility * 0.15
        - max_drawdown * 0.10
    )

    # Trend adjustment

    if current_price > sma_200:

        long_score += 10
        medium_score += 5

    else:

        long_score -= 10
        medium_score -= 5

    scores = {

        "Short-term (1–3 months)": short_score,

        "Medium-term (3–12 months)": medium_score,

        "Long-term (1–5 years)": long_score

    }

    recommended = max(
        scores,
        key=scores.get
    )

    confidence = round(
        np.clip(scores[recommended], 0, 100),
        2
    )

    reasons = {

        "Short-term (1–3 months)": (
            "Recent price momentum and short-term "
            "performance contributed to this recommendation."
        ),

        "Medium-term (3–12 months)": (
            "Medium-term historical returns and risk "
            "balance contributed to this recommendation."
        ),

        "Long-term (1–5 years)": (
            "Longer-term historical performance and "
            "price trend contributed to this recommendation."
        )

    }

    return {

        "Recommended Horizon": recommended,

        "AI Confidence Score": confidence,

        "Reason": reasons[recommended]

    }


# --------------------------------------------------
# INVESTMENT INPUTS
# --------------------------------------------------

st.subheader("💰 Enter Your Investment Details")

num_holdings = st.number_input(
    "Number of stock investments",
    min_value=1,
    max_value=10,
    value=3,
    step=1
)

holdings = []

for i in range(int(num_holdings)):

    with st.expander(
        f"Investment {i + 1}",
        expanded=True
    ):

        col1, col2, col3 = st.columns(3)

        with col1:

            stock = st.selectbox(
                "Select Stock",
                list(stocks.keys()),
                key=f"stock_{i}"
            )

        data = load_stock_data(stock)

        if data is None:

            st.error(
                f"Price data unavailable for {stock}."
            )

            continue

        current_price = float(
            data["Close"].iloc[-1]
        )

        latest_date = data.index[-1].date()

        with col2:

            investment_amount = st.number_input(
                "Investment Amount (₹)",
                min_value=100.0,
                value=10000.0,
                step=1000.0,
                key=f"amount_{i}"
            )

        quantity = int(
            investment_amount // current_price
        )

        actual_investment = (
            quantity * current_price
        )

        remaining_cash = (
            investment_amount - actual_investment
        )

        with col3:

            st.metric(
                "Latest Available Price",
                f"₹{current_price:,.2f}"
            )

            st.caption(
                f"Price date: {latest_date}"
            )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Calculated Quantity",
            quantity
        )

        col5.metric(
            "Actual Investment",
            f"₹{actual_investment:,.2f}"
        )

        col6.metric(
            "Remaining Cash",
            f"₹{remaining_cash:,.2f}"
        )

        col7, col8 = st.columns(2)

        with col7:

            investment_horizon = st.selectbox(
                "Investment Horizon",
                [
                    "Short-term (1–3 months)",
                    "Medium-term (3–12 months)",
                    "Long-term (1–5 years)"
                ],
                index=1,
                key=f"horizon_{i}"
            )

        with col8:

            target_return = st.number_input(
                "Your Target Return (%)",
                min_value=0.1,
                max_value=500.0,
                value=15.0,
                step=1.0,
                key=f"target_{i}"
            )

        acceptable_loss = st.number_input(
            "Maximum Acceptable Loss (%)",
            min_value=0.1,
            max_value=100.0,
            value=8.0,
            step=1.0,
            key=f"loss_{i}"
        )

        holdings.append({

            "Stock": stock,

            "Quantity": quantity,

            "Current Price": current_price,

            "Investment Amount": investment_amount,

            "Actual Investment": actual_investment,

            "Remaining Cash": remaining_cash,

            "Investment Horizon": investment_horizon,

            "Target Return": target_return,

            "Acceptable Loss": acceptable_loss

        })


# ==================================================
# ANALYZE PORTFOLIO
# ==================================================

if st.button(
    "Analyze My Investment",
    type="primary"
):

    if not holdings:

        st.error("Please enter a valid investment.")

        st.stop()

    if any(h["Quantity"] == 0 for h in holdings):

        st.error(
            "Increase your investment amount so that "
            "at least one share can be purchased."
        )

        st.stop()

    # --------------------------------------------------
    # INITIALIZE PORTFOLIO DATA
    # --------------------------------------------------

    portfolio = []

    historical_prices = {}

    forecast_data = []


    # --------------------------------------------------
    # PROCESS EACH HOLDING
    # --------------------------------------------------

    for holding in holdings:

        stock = holding["Stock"]

        quantity = holding["Quantity"]

        current_price = holding["Current Price"]

        data = load_stock_data(stock)

        if data is None:

            st.error(
                f"Unable to load data for {stock}."
            )

            st.stop()

        invested = quantity * current_price

        current_value = quantity * current_price

        # --------------------------------------------------
        # HISTORICAL RETURNS
        # --------------------------------------------------

        daily_returns = np.log(
            data["Close"] / data["Close"].shift(1)
        ).dropna()

        if len(daily_returns) < 60:

            st.error(
                f"Not enough historical data for {stock}."
            )

            st.stop()

        # --------------------------------------------------
        # FORECAST HORIZON
        # --------------------------------------------------

        horizon = holding["Investment Horizon"]

        if horizon == "Short-term (1–3 months)":

            forecast_days = 63

        elif horizon == "Medium-term (3–12 months)":

            forecast_days = 126

        else:

            forecast_days = 252

        # --------------------------------------------------
        # HISTORICAL RETURN AND VOLATILITY
        # --------------------------------------------------

        daily_mean = daily_returns.mean()

        daily_volatility = daily_returns.std()

        expected_return = (
            np.exp(daily_mean * forecast_days) - 1
        ) * 100

        uncertainty = (
            1.645 *
            daily_volatility *
            np.sqrt(forecast_days)
        )

        bearish_return = (
            np.exp(
                daily_mean * forecast_days - uncertainty
            ) - 1
        ) * 100

        bullish_return = (
            np.exp(
                daily_mean * forecast_days + uncertainty
            ) - 1
        ) * 100

        # --------------------------------------------------
        # FUTURE PRICES
        # --------------------------------------------------

        bearish_price = (
            current_price *
            (1 + bearish_return / 100)
        )

        expected_price = (
            current_price *
            (1 + expected_return / 100)
        )

        bullish_price = (
            current_price *
            (1 + bullish_return / 100)
        )

        # --------------------------------------------------
        # FUTURE INVESTMENT VALUES
        # --------------------------------------------------

        bearish_value = quantity * bearish_price

        expected_value = quantity * expected_price

        bullish_value = quantity * bullish_price

        # --------------------------------------------------
        # POTENTIAL PROFIT / LOSS
        # --------------------------------------------------

        bearish_profit = bearish_value - invested

        expected_profit = expected_value - invested

        bullish_profit = bullish_value - invested

        # --------------------------------------------------
        # TARGET AND STOP LOSS
        # --------------------------------------------------

        target_price = (
            current_price *
            (1 + holding["Target Return"] / 100)
        )

        stop_loss_price = (
            current_price *
            (1 - holding["Acceptable Loss"] / 100)
        )

        # --------------------------------------------------
        # HISTORICAL RISK
        # --------------------------------------------------

        annualized_volatility = (
            daily_volatility *
            np.sqrt(252) * 100
        )

        # --------------------------------------------------
        # AI HORIZON RECOMMENDATION
        # --------------------------------------------------

        ai_horizon = recommend_investment_horizon(data)

        # --------------------------------------------------
        # STORE PORTFOLIO INFORMATION
        # --------------------------------------------------

        portfolio.append({

            "Stock": stock,

            "Quantity": quantity,

            "Current Price (₹)": current_price,

            "Invested (₹)": invested,

            "Current Value (₹)": current_value,

            "Target Price (₹)": target_price,

            "Stop-Loss Reference (₹)": stop_loss_price,

            "Your Selected Horizon": horizon,

            "AI Recommended Horizon": ai_horizon[
                "Recommended Horizon"
            ],

            "AI Confidence Score": ai_horizon[
                "AI Confidence Score"
            ],

            "AI Recommendation Reason": ai_horizon[
                "Reason"
            ],

            "Expected Return (%)": expected_return,

            "Annualized Volatility (%)": annualized_volatility

        })

        # --------------------------------------------------
        # STORE FORECAST INFORMATION
        # --------------------------------------------------

        forecast_data.append({

            "Stock": stock,

            "Investment": invested,

            "Bearish Value": bearish_value,

            "Expected Value": expected_value,

            "Bullish Value": bullish_value,

            "Bearish Profit/Loss": bearish_profit,

            "Expected Profit/Loss": expected_profit,

            "Bullish Profit/Loss": bullish_profit,

            "Bearish Return (%)": bearish_return,

            "Expected Return (%)": expected_return,

            "Bullish Return (%)": bullish_return,

            "Target Price": target_price,

            "Stop-Loss": stop_loss_price

        })

        # --------------------------------------------------
        # HISTORICAL PORTFOLIO PRICES
        # --------------------------------------------------

        weighted_prices = quantity * data["Close"]

        if stock in historical_prices:

            historical_prices[stock] = (
                historical_prices[stock].add(
                    weighted_prices,
                    fill_value=0
                )
            )

        else:

            historical_prices[stock] = (
                weighted_prices.copy()
            )

    # --------------------------------------------------
    # CREATE DATAFRAMES
    # --------------------------------------------------

    portfolio_df = pd.DataFrame(portfolio)

    forecast_df = pd.DataFrame(forecast_data)


    # ==================================================
    # PORTFOLIO SUMMARY
    # ==================================================

    total_invested = portfolio_df[
        "Invested (₹)"
    ].sum()

    total_current_value = portfolio_df[
        "Current Value (₹)"
    ].sum()

    total_remaining_cash = sum(
        h["Remaining Cash"] for h in holdings
    )

    st.divider()

    st.subheader("📊 Investment Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Investment",
        f"₹{total_invested:,.2f}"
    )

    col2.metric(
        "Current Market Value",
        f"₹{total_current_value:,.2f}"
    )

    col3.metric(
        "Remaining Cash",
        f"₹{total_remaining_cash:,.2f}"
    )

    col4.metric(
        "Number of Holdings",
        len(portfolio_df)
    )

    st.info(
        "Your investment starts at the latest available "
        "market price. Initial profit/loss is therefore zero. "
        "The following sections estimate possible future outcomes."
    )


    # ==================================================
    # INDIVIDUAL INVESTMENT DETAILS
    # ==================================================

    st.divider()

    st.subheader("📈 Individual Investment Details")

    st.dataframe(

        portfolio_df.style.format({

            "Current Price (₹)": "₹{:,.2f}",

            "Invested (₹)": "₹{:,.2f}",

            "Current Value (₹)": "₹{:,.2f}",

            "Target Price (₹)": "₹{:,.2f}",

            "Stop-Loss Reference (₹)": "₹{:,.2f}",

            "Expected Return (%)": "{:.2f}%",

            "Annualized Volatility (%)": "{:.2f}%"

        }),

        use_container_width=True,

        hide_index=True

    )


    # ==================================================
    # AI INVESTMENT HORIZON ANALYSIS
    # ==================================================

    st.divider()

    st.subheader("🧠 AI-Suggested Investment Horizon")

    st.write(
        "FinSight AI independently evaluates historical "
        "stock performance, volatility and price trends "
        "to suggest a suitable investment horizon."
    )

    for _, row in portfolio_df.iterrows():

        st.markdown(f"### 📊 {row['Stock']}")

        col1, col2 = st.columns(2)

        with col1:

            st.info(
                f"**Your Selected Horizon**\n\n"
                f"{row['Your Selected Horizon']}"
            )

        with col2:

            st.success(
                f"**FinSight AI Recommendation**\n\n"
                f"{row['AI Recommended Horizon']}"
            )

        if row["AI Recommended Horizon"] != "Insufficient Data":

            st.metric(
                "Experimental AI Ranking Score",
                f"{row['AI Confidence Score']:.2f}/100"
            )

            st.write(
                f"**Why this recommendation?** "
                f"{row['AI Recommendation Reason']}"
            )

            if (
                row["Your Selected Horizon"]
                == row["AI Recommended Horizon"]
            ):

                st.success(
                    "Your selected investment horizon matches "
                    "FinSight AI's recommendation."
                )

            else:

                st.warning(
                    "Your selected horizon differs from the AI suggestion. "
                    "Consider reviewing the historical risk and return "
                    "characteristics before making a decision."
                )

        else:

            st.warning(
                "More historical data is required before "
                "FinSight AI can suggest an investment horizon."
            )

        st.divider()


    # ==================================================
    # FUTURE INVESTMENT SCENARIOS
    # ==================================================

    st.subheader("🔮 Future Investment Scenarios")

    st.write(
        "These scenarios use historical daily returns "
        "and volatility to estimate possible outcomes."
    )

    total_bearish = forecast_df[
        "Bearish Value"
    ].sum()

    total_expected = forecast_df[
        "Expected Value"
    ].sum()

    total_bullish = forecast_df[
        "Bullish Value"
    ].sum()

    bearish_profit = total_bearish - total_invested

    expected_profit = total_expected - total_invested

    bullish_profit = total_bullish - total_invested

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "🔴 Bearish Scenario",
        f"₹{total_bearish:,.2f}",
        delta=f"₹{bearish_profit:,.2f}",
        delta_color="inverse"
    )

    col2.metric(
        "🟡 Base Scenario",
        f"₹{total_expected:,.2f}",
        delta=f"₹{expected_profit:,.2f}"
    )

    col3.metric(
        "🟢 Bullish Scenario",
        f"₹{total_bullish:,.2f}",
        delta=f"₹{bullish_profit:,.2f}"
    )

    scenario_chart = pd.DataFrame({

        "Scenario": [
            "Bearish",
            "Base",
            "Bullish"
        ],

        "Estimated Portfolio Value": [
            total_bearish,
            total_expected,
            total_bullish
        ]

    })

    fig = px.bar(
        scenario_chart,
        x="Scenario",
        y="Estimated Portfolio Value",
        title="Potential Future Portfolio Value",
        text_auto=".2s"
    )

    fig.update_layout(
        template="plotly_dark",
        yaxis_title="Estimated Value (₹)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # ==================================================
    # STOCK-WISE FORECAST
    # ==================================================

    st.subheader("📋 Stock-wise Future Analysis")

    display_forecast = forecast_df[[

        "Stock",

        "Investment",

        "Bearish Value",

        "Expected Value",

        "Bullish Value",

        "Expected Return (%)"

    ]].copy()

    st.dataframe(

        display_forecast.style.format({

            "Investment": "₹{:,.2f}",

            "Bearish Value": "₹{:,.2f}",

            "Expected Value": "₹{:,.2f}",

            "Bullish Value": "₹{:,.2f}",

            "Expected Return (%)": "{:.2f}%"

        }),

        use_container_width=True,

        hide_index=True

    )


    # ==================================================
    # INVESTMENT STRATEGY
    # ==================================================

    st.divider()

    st.subheader("🎯 Investment Targets & Exit References")

    strategy_df = forecast_df[[

        "Stock",

        "Target Price",

        "Stop-Loss"

    ]].copy()

    st.dataframe(

        strategy_df.style.format({

            "Target Price": "₹{:,.2f}",

            "Stop-Loss": "₹{:,.2f}"

        }),

        use_container_width=True,

        hide_index=True

    )

    st.caption(
        "Target and stop-loss levels are based on your "
        "preferences. They are reference levels, not guaranteed signals."
    )


    # ==================================================
    # PORTFOLIO ALLOCATION
    # ==================================================

    st.divider()

    st.subheader("🥧 Portfolio Allocation")

    allocation = (
        portfolio_df.groupby("Stock")["Current Value (₹)"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        allocation,
        names="Stock",
        values="Current Value (₹)",
        hole=0.4,
        title="Investment Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # ==================================================
    # HISTORICAL PORTFOLIO RISK
    # ==================================================

    st.divider()

    st.subheader("⚠️ Historical Portfolio Risk")

    historical_df = pd.concat(
        historical_prices,
        axis=1,
        join="inner"
    ).dropna()

    if len(historical_df) >= 2:

        portfolio_values = historical_df.sum(axis=1)

        portfolio_returns = (
            portfolio_values.pct_change().dropna()
        )

        annualized_volatility = (
            portfolio_returns.std() *
            np.sqrt(252) * 100
        )

        running_peak = portfolio_values.cummax()

        drawdown = (
            portfolio_values / running_peak - 1
        ) * 100

        max_drawdown = drawdown.min()

        col1, col2 = st.columns(2)

        col1.metric(
            "Annualized Volatility",
            f"{annualized_volatility:.2f}%"
        )

        col2.metric(
            "Maximum Historical Drawdown",
            f"{max_drawdown:.2f}%"
        )

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=portfolio_values.index,
            y=portfolio_values,
            mode="lines",
            name="Portfolio Value"
        ))

        fig.update_layout(
            title="Historical Portfolio Value",
            xaxis_title="Date",
            yaxis_title="Portfolio Value (₹)",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        fig2 = go.Figure()

        fig2.add_trace(go.Scatter(
            x=drawdown.index,
            y=drawdown,
            mode="lines",
            fill="tozeroy",
            name="Portfolio Drawdown"
        ))

        fig2.update_layout(
            title="Historical Portfolio Drawdown",
            xaxis_title="Date",
            yaxis_title="Drawdown (%)",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    else:

        st.warning(
            "Not enough common historical dates "
            "to calculate portfolio risk."
        )


    # ==================================================
    # FINSIGHT AI INSIGHTS
    # ==================================================

    st.divider()

    st.subheader("🤖 FinSight AI Investment Insights")

    best_stock = forecast_df.loc[
        forecast_df["Expected Return (%)"].idxmax()
    ]

    worst_stock = forecast_df.loc[
        forecast_df["Expected Return (%)"].idxmin()
    ]

    st.write(
        f"**Highest historical-return-based estimate:** "
        f"{best_stock['Stock']} "
        f"({best_stock['Expected Return (%)']:.2f}%)"
    )

    st.write(
        f"**Lowest historical-return-based estimate:** "
        f"{worst_stock['Stock']} "
        f"({worst_stock['Expected Return (%)']:.2f}%)"
    )


    # ==================================================
    # AI STOCK ALTERNATIVES
    # ==================================================

    st.divider()

    st.subheader("🤖 AI Stock Alternatives")

    st.write(
        "FinSight AI compares your selected stocks with "
        "other available Indian stocks to identify "
        "potential alternatives."
    )

    for i, holding in enumerate(holdings):

        selected_stock = holding["Stock"]

        investment_horizon = holding["Investment Horizon"]

        investment_amount = holding["Investment Amount"]

        st.markdown(
            f"### Alternatives for {selected_stock}"
        )

        risk_preference = st.selectbox(

            "Choose Your Risk Preference",

            [
                "Low Risk",
                "Moderate Risk",
                "High Risk"
            ],

            index=1,

            key=f"risk_{i}_{selected_stock}"

        )

        recommendations = recommend_stocks(

            selected_stock,

            investment_horizon,

            risk_preference

        )

        if recommendations.empty:

            st.warning(
                "No alternative recommendations available."
            )

            continue

        top_recommendations = (
            recommendations.head(3).copy()
        )

        # Affordable quantity within the same budget

        top_recommendations["Affordable Quantity"] = (

            investment_amount //
            top_recommendations["Current Price"]

        ).astype(int)

        top_recommendations["Required Investment"] = (

            top_recommendations["Affordable Quantity"] *
            top_recommendations["Current Price"]

        )

        top_recommendations = top_recommendations[
            top_recommendations["Affordable Quantity"] > 0
        ]

        if top_recommendations.empty:

            st.info(
                "Your budget is insufficient to purchase "
                "one share of the available alternatives."
            )

            continue

        st.dataframe(

            top_recommendations[[

                "Stock",

                "Current Price",

                "Annual Return (%)",

                "Volatility (%)",

                "Maximum Drawdown (%)",

                "AI Score",

                "Affordable Quantity",

                "Required Investment"

            ]].style.format({

                "Current Price": "₹{:,.2f}",

                "Annual Return (%)": "{:.2f}%",

                "Volatility (%)": "{:.2f}%",

                "Maximum Drawdown (%)": "{:.2f}%",

                "AI Score": "{:.2f}",

                "Required Investment": "₹{:,.2f}"

            }),

            use_container_width=True,

            hide_index=True

        )

        best_alternative = top_recommendations.iloc[0]

        st.success(

            f"Top-ranked alternative: "
            f"{best_alternative['Stock']} "
            f"with an experimental AI score of "
            f"{best_alternative['AI Score']:.2f}/100."

        )

        st.caption(
            "Recommendations are based on historical returns, "
            "volatility, drawdown, trend and momentum. "
            "A higher score does not guarantee better future returns."
        )


    # ==================================================
    # DISCLAIMER
    # ==================================================

    st.divider()

    st.warning(
        "These are statistical scenarios based on historical "
        "data, not guaranteed predictions. Actual market returns "
        "may differ substantially. The recommendation score is "
        "experimental and is not a probability of profit."
    )

    st.caption(
        "Prices use the latest available closing price in your "
        "local CSV dataset, not a live NSE quote. Share quantities "
        "are whole shares. Remaining cash is excluded from stock "
        "portfolio forecasts. Brokerage, taxes and slippage "
        "are not included."
    )
