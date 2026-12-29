import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  ArrowLeft,
  Activity,
  TrendingUp,
  TrendingDown,
  Minus,
  BarChart3,
  AlertCircle,
  Gauge,
  BrainCircuit,
} from "lucide-react";

import api from "../services/api";
import "./TechnicalAnalysis.css";

function TechnicalAnalysis() {
  const { symbol } = useParams();

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchTechnicalAnalysis = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await api.get(
          `/api/stocks/${symbol}/technical-analysis`
        );

        setData(response.data);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          "Unable to load technical analysis."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchTechnicalAnalysis();
  }, [symbol]);

  if (loading) {
    return <div className="technical-loading">Loading technical analysis...</div>;
  }

  if (error || !data) {
    return (
      <div className="technical-loading">
        <AlertCircle size={35} />
        <h2>Analysis unavailable</h2>
        <p>{error || "No technical data found."}</p>
        <Link to="/dashboard">Back to Dashboard</Link>
      </div>
    );
  }

  const analysis = data.technical_analysis;
  const indicators = analysis.indicators;
  const signals = analysis.signals;

  const indicatorGroups = [
    {
      title: "Moving Averages",
      items: [
        ["SMA 20", indicators.SMA_20],
        ["SMA 50", indicators.SMA_50],
        ["SMA 200", indicators.SMA_200],
        ["EMA 20", indicators.EMA_20],
        ["EMA 50", indicators.EMA_50],
      ],
    },
    {
      title: "Momentum Indicators",
      items: [
        ["MACD", indicators.MACD],
        ["MACD Signal", indicators.MACD_Signal],
        ["MACD Histogram", indicators.MACD_Histogram],
        ["RSI", indicators.RSI],
      ],
    },
    {
      title: "Volatility Indicators",
      items: [
        ["Bollinger Upper", indicators.Bollinger_Upper],
        ["Bollinger Lower", indicators.Bollinger_Lower],
        ["ATR", indicators.ATR],
      ],
    },
  ];

  const signalItems = [
    ["RSI", signals.RSI],
    ["MACD", signals.MACD],
    ["Market Trend", signals.Trend],
  ];

  const getSignalClass = (signal) => {
    const value = String(signal).toLowerCase();

    if (value.includes("bullish") || value.includes("uptrend")) {
      return "signal-bullish";
    }

    if (value.includes("bearish") || value.includes("downtrend")) {
      return "signal-bearish";
    }

    return "signal-neutral";
  };

  const SignalIcon = ({ signal }) => {
    const value = String(signal).toLowerCase();

    if (value.includes("bullish") || value.includes("uptrend")) {
      return <TrendingUp size={20} />;
    }

    if (value.includes("bearish") || value.includes("downtrend")) {
      return <TrendingDown size={20} />;
    }

    return <Minus size={20} />;
  };

  return (
    <div className="technical-page">

      {/* Header */}
      <header className="technical-header">
        <Link to={`/stock/${symbol}`} className="technical-back">
          <ArrowLeft size={18} />
          Back to Stock Analysis
        </Link>
        <Link
          to={`/stock/${symbol}/prediction`}
          className="prediction-analysis-btn"
        >
          <BrainCircuit size={18} />
          Explore AI Stock Prediction
        </Link>

        <div className="technical-label">
          <Activity size={18} />
          TECHNICAL ANALYSIS
        </div>

        <h1>{data.company}</h1>
        <p>{data.symbol} · NSE Equity</p>
      </header>

      {/* Price Card */}
      <section className="technical-price-card">
        <div>
          <span>Latest Available Price</span>
          <h2>
            ₹{Number(analysis.latest_price).toLocaleString("en-IN")}
          </h2>
        </div>

        <div className="price-card-icon">
          <BarChart3 size={35} />
        </div>
      </section>

      {/* Trading Signals */}
      <section className="technical-section">
        <div className="technical-section-heading">
          <div>
            <h2>Technical Signals</h2>
            <p>Indicator-based market interpretation</p>
          </div>
          <Gauge size={25} />
        </div>

        <div className="signals-grid">
          {signalItems.map(([name, signal]) => (
            <div
              className={`signal-card ${getSignalClass(signal)}`}
              key={name}
            >
              <div className="signal-icon">
                <SignalIcon signal={signal} />
              </div>

              <span>{name}</span>
              <h3>{signal}</h3>
            </div>
          ))}
        </div>
      </section>

      {/* Indicator Groups */}
      {indicatorGroups.map((group) => (
        <section className="technical-section" key={group.title}>
          <div className="technical-section-heading">
            <div>
              <h2>{group.title}</h2>
              <p>Calculated technical indicator values</p>
            </div>
            <Activity size={23} />
          </div>

          <div className="indicators-grid">
            {group.items.map(([name, value]) => (
              <div className="indicator-card" key={name}>
                <span>{name}</span>
                <h3>
                  {value === null || value === undefined
                    ? "N/A"
                    : Number(value).toLocaleString("en-IN", {
                        maximumFractionDigits: 2,
                      })}
                </h3>
              </div>
            ))}
          </div>
        </section>
      ))}

      {/* RSI Interpretation */}
      <section className="technical-section">
        <h2>RSI Interpretation</h2>
        <p className="rsi-description">
          RSI measures the strength and speed of recent price movements.
        </p>

        <div className="rsi-scale">
          <div className="rsi-zone oversold">Oversold</div>
          <div className="rsi-zone neutral-zone">Neutral</div>
          <div className="rsi-zone overbought">Overbought</div>
        </div>

        <div className="rsi-value">
          Current RSI: <strong>{indicators.RSI}</strong>
        </div>

        <p className="rsi-note">
          General interpretation: below 30 is oversold, above 70 is
          overbought, and values between them are generally considered
          neutral. These are guidelines, not standalone trading signals.
        </p>
      </section>

      {/* Disclaimer */}
      <div className="technical-disclaimer">
        <AlertCircle size={19} />
        <p>
          Technical indicators are based on historical price data.
          They do not guarantee future market movements and should
          not be used as the sole basis for investment decisions.
          Price shown is the latest available price, not necessarily
          a live market quote.
        </p>
      </div>

    </div>
  );
}

export default TechnicalAnalysis;