import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  ArrowLeft,
  TrendingUp,
  TrendingDown,
  Activity,
  BarChart3,
  IndianRupee,
  CalendarDays,
  AlertCircle,
  BrainCircuit,
} from "lucide-react";

import api from "../services/api";
import "./StockAnalysis.css";

function StockAnalysis() {
  const { symbol } = useParams();

  const [stock, setStock] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchAnalysis = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await api.get(
          `/api/stocks/${symbol}/analysis`
        );

        setStock(response.data);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          "Unable to load stock analysis."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchAnalysis();
  }, [symbol]);

  if (loading) {
    return (
      <div className="analysis-loading">
        <div className="loader"></div>
        <p>Loading stock analysis...</p>
      </div>
    );
  }

  if (error || !stock) {
    return (
      <div className="analysis-error">
        <AlertCircle size={40} />
        <h2>Unable to load analysis</h2>
        <p>{error || "Stock data not found."}</p>
        <Link to="/dashboard" className="back-link">
          <ArrowLeft size={18} /> Back to Dashboard
        </Link>
      </div>
    );
  }

  const metrics = [
    {
      title: "Latest Available Price",
      value: `₹${Number(stock.latest_price).toLocaleString("en-IN")}`,
      icon: IndianRupee,
      color: "green",
    },
    {
      title: "Average Daily Return",
      value: `${Number(stock.average_daily_return).toFixed(3)}%`,
      icon: TrendingUp,
      color: "blue",
    },
    {
      title: "Daily Volatility",
      value: `${Number(stock.daily_volatility).toFixed(3)}%`,
      icon: Activity,
      color: "purple",
    },
    {
      title: "Maximum Drawdown",
      value: `${Number(stock.maximum_drawdown).toFixed(2)}%`,
      icon: TrendingDown,
      color: "red",
    },
  ];

  const monthlyReturns = stock.monthly_returns || [];
  const annualReturns = stock.annual_returns || [];

  const maxMonthlyReturn = Math.max(
    1,
    ...monthlyReturns.map((item) => Math.abs(Number(item.return)))
  );

  return (
    <div className="stock-analysis">

      {/* Header */}
      <header className="analysis-header">
        <Link to="/dashboard" className="back-link">
          <ArrowLeft size={18} />
          Back to Dashboard
        </Link>

        <div className="header-label">
          <BarChart3 size={18} />
          FINANCIAL ANALYSIS
        </div>

        <h1>{stock.company}</h1>

        <div className="stock-symbol">
          {stock.symbol} <span>• NSE Equity</span>
        </div>
        <Link
            to={`/stock/${symbol}/technical`}
            className="technical-analysis-btn"
            >
            <BarChart3 size={18} />
            Explore Technical Analysis
    </Link>
    <Link
      to={`/stock/${symbol}/prediction`}
      className="prediction-analysis-btn"
    >
      <BrainCircuit size={18} />
      Explore AI Stock Prediction
    </Link>
      </header>

      {/* Metric Cards */}
      <section className="metrics-grid">
        {metrics.map((metric, index) => {
          const Icon = metric.icon;

          return (
            <div
              className={`metric-card ${metric.color}`}
              key={index}
            >
              <div className="metric-top">
                <span>{metric.title}</span>
                <div className="metric-icon">
                  <Icon size={21} />
                </div>
              </div>

              <h2>{metric.value}</h2>
            </div>
          );
        })}
      </section>

      {/* Monthly Returns */}
      <section className="analysis-section">
        <div className="section-heading">
          <div>
            <h2>Monthly Performance</h2>
            <p>Historical monthly percentage returns</p>
          </div>

          <CalendarDays size={24} />
        </div>

        <div className="monthly-list">
          {monthlyReturns.map((item, index) => {
            const value = Number(item.return);
            const positive = value >= 0;
            const width = Math.max(
              2,
              (Math.abs(value) / maxMonthlyReturn) * 100
            );

            return (
              <div className="monthly-row" key={index}>
                <span className="month-date">
                  {item.date}
                </span>

                <div className="monthly-track">
                  <div
                    className={`monthly-bar ${
                      positive ? "positive" : "negative"
                    }`}
                    style={{ width: `${width}%` }}
                  />
                </div>

                <span
                  className={`monthly-value ${
                    positive ? "positive-text" : "negative-text"
                  }`}
                >
                  {positive ? "+" : ""}
                  {value.toFixed(2)}%
                </span>
              </div>
            );
          })}
        </div>
      </section>

      {/* Annual Returns */}
      <section className="analysis-section">
        <div className="section-heading">
          <div>
            <h2>Annual Performance</h2>
            <p>Year-wise historical returns</p>
          </div>

          <TrendingUp size={24} />
        </div>

        <div className="annual-grid">
          {annualReturns.map((item, index) => {
            const value = Number(item.return);
            const positive = value >= 0;

            return (
              <div className="annual-card" key={index}>
                <span className="annual-year">
                  {item.year}
                </span>

                <h2 className={
                  positive ? "positive-text" : "negative-text"
                }>
                  {positive ? "+" : ""}
                  {value.toFixed(2)}%
                </h2>

                <span className="annual-label">
                  Annual Return
                </span>
              </div>
            );
          })}
        </div>
      </section>

      {/* Disclaimer */}
      <div className="analysis-disclaimer">
        <AlertCircle size={18} />
        <p>
          This analysis is based on historical data. Historical
          performance does not guarantee future returns.
          The displayed price is the latest available price,
          not necessarily a live market quote.
        </p>
      </div>

    </div>
  );
}

export default StockAnalysis;