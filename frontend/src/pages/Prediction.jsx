import "./Prediction.css";
import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  ArrowLeft,
  BrainCircuit,
  TrendingUp,
  TrendingDown,
  Activity,
  AlertTriangle,
  Target,
  BarChart3,
  Lightbulb,
  ShieldAlert,
} from "lucide-react";

import api from "../services/api";

function Prediction() {
  const { symbol } = useParams();

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchPrediction = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await api.get(
          `/api/stocks/${symbol}/prediction`
        );

        setData(response.data);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          "Unable to load stock prediction."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchPrediction();
  }, [symbol]);

  if (loading) {
    return (
      <div className="prediction-loading">
        <div className="prediction-loader"></div>
        Analyzing stock data...
      </div>
    );
  }

  if (error || !data?.prediction) {
    return (
      <div className="prediction-error">
        <AlertTriangle size={30} />
        <h2>Unable to load prediction</h2>
        <p>{error || "Prediction data is unavailable."}</p>
      </div>
    );
  }

  const p = data.prediction;

  const currentPrice = Number(p["Current Price"]);
  const predictedPrice = Number(p["Predicted Price"]);
  const predictedReturn = Number(p["Predicted Return (%)"]);
  const lowerPrice = Number(p["Lower Price Estimate"]);
  const upperPrice = Number(p["Upper Price Estimate"]);
  const modelMAE = Number(p["Model MAE (%)"]);
  const baselineMAE = Number(p["Baseline MAE (%)"]);

  const isPositive = predictedReturn >= 0;
  const modelBetter = modelMAE < baselineMAE;

  const range = upperPrice - lowerPrice;

  const position =
    range > 0
      ? ((predictedPrice - lowerPrice) / range) * 100
      : 50;

  const validNumbers = [
    currentPrice,
    predictedPrice,
    predictedReturn,
    lowerPrice,
    upperPrice,
    modelMAE,
    baselineMAE,
  ].every(Number.isFinite);

  if (!validNumbers) {
    return (
      <div className="prediction-error">
        Invalid prediction data received from the server.
      </div>
    );
  }

  const outlook =
    predictedReturn > 0.5
      ? "Bullish Outlook"
      : predictedReturn < -0.5
      ? "Bearish Outlook"
      : "Neutral Outlook";

  const interpretation =
    predictedReturn > 0.5
      ? `The AI model estimates a potential price increase of ${Math.abs(
          predictedReturn
        ).toFixed(2)}% over the next ${
          p["Prediction Days"]
        } trading days. The predicted price is ₹${predictedPrice.toFixed(
          2
        )}, compared with the current price of ₹${currentPrice.toFixed(2)}.`
      : predictedReturn < -0.5
      ? `The AI model estimates a potential price decrease of ${Math.abs(
          predictedReturn
        ).toFixed(2)}% over the next ${
          p["Prediction Days"]
        } trading days. The predicted price is ₹${predictedPrice.toFixed(
          2
        )}, compared with the current price of ₹${currentPrice.toFixed(2)}.`
      : `The AI model estimates relatively limited price movement of ${predictedReturn.toFixed(
          2
        )}% over the next ${
          p["Prediction Days"]
        } trading days. The predicted price is ₹${predictedPrice.toFixed(
          2
        )}.`;

  const formatPrice = (value) =>
    `₹${value.toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`;

  return (
    <div className="prediction-page">

      <Link to={`/stock/${symbol}`} className="prediction-back">
        <ArrowLeft size={18} />
        Back to Stock Analysis
      </Link>

      {/* Header */}

      <div className="prediction-header">
        <div>
          <span className="prediction-label">
            <BrainCircuit size={18} />
            AI POWERED ANALYSIS
          </span>

          <h1>{data.company}</h1>
          <p>{data.symbol} · Stock Price Prediction</p>
        </div>

        <div className="prediction-horizon">
          <span>Prediction Horizon</span>
          <strong>{p["Prediction Days"]} Trading Days</strong>
        </div>
      </div>

      {/* Main Prediction */}

      <div className="prediction-main-card">

        <div>
          <span className="metric-label">Current Price</span>
          <h2>{formatPrice(currentPrice)}</h2>
        </div>

        <div className="prediction-arrow">
          {isPositive ? (
            <TrendingUp size={32} />
          ) : (
            <TrendingDown size={32} />
          )}
        </div>

        <div>
          <span className="metric-label">AI Predicted Price</span>
          <h2>{formatPrice(predictedPrice)}</h2>
        </div>

        <div className={`prediction-return ${isPositive ? "positive" : "negative"}`}>
          {isPositive ? "+" : ""}
          {predictedReturn.toFixed(2)}%
        </div>

      </div>

      {/* Prediction Overview */}

      <h2 className="prediction-section-title">
        Prediction Overview
      </h2>

      <div className="prediction-grid">

        <div className="prediction-card">
          <Target />
          <span>Predicted Return</span>
          <h3 className={isPositive ? "positive-text" : "negative-text"}>
            {predictedReturn > 0 ? "+" : ""}
            {predictedReturn.toFixed(2)}%
          </h3>
        </div>

        <div className="prediction-card">
          <Activity />
          <span>Lower Price Estimate</span>
          <h3>{formatPrice(lowerPrice)}</h3>
        </div>

        <div className="prediction-card">
          <TrendingUp />
          <span>Upper Price Estimate</span>
          <h3>{formatPrice(upperPrice)}</h3>
        </div>

        <div className="prediction-card">
          <BarChart3 />
          <span>Prediction Period</span>
          <h3>{p["Prediction Days"]} Days</h3>
        </div>

      </div>

      {/* AI Interpretation */}

      <h2 className="prediction-section-title">
        AI Prediction Interpretation
      </h2>

      <div className={`ai-interpretation ${isPositive ? "interpretation-positive" : "interpretation-negative"}`}>

        <div className="interpretation-heading">
          <div className="interpretation-icon">
            <BrainCircuit size={24} />
          </div>

          <div>
            <span>MODEL OUTLOOK</span>
            <h3>{outlook}</h3>
          </div>
        </div>

        <p>{interpretation}</p>

        <div className="interpretation-details">
          <div>
            <span>Expected Price Change</span>
            <strong className={isPositive ? "positive-text" : "negative-text"}>
              {formatPrice(predictedPrice - currentPrice)}
            </strong>
          </div>

          <div>
            <span>Prediction Period</span>
            <strong>{p["Prediction Days"]} Trading Days</strong>
          </div>
        </div>

        <div className="interpretation-note">
          <Lightbulb size={19} />
          <p>
            This interpretation is generated from the model's predicted
            return. It describes the model's output, not a guaranteed
            future market movement.
          </p>
        </div>

      </div>

      {/* Estimated Price Range */}

      <div className="prediction-range-card">

        <h2>Estimated Price Range</h2>

        <div className="range-values">
          <span>{formatPrice(lowerPrice)}</span>
          <span>{formatPrice(upperPrice)}</span>
        </div>

        <div className="range-track">
          <div
            className="range-marker"
            style={{
              left: `${Math.max(0, Math.min(100, position))}%`,
            }}
          />
        </div>

        <div className="range-predicted">
          Predicted Price:
          <strong>{formatPrice(predictedPrice)}</strong>
        </div>

      </div>

      {/* Model Performance */}

      <h2 className="prediction-section-title">
        Model Performance
      </h2>

      <div className="model-performance">

        <div>
          <span>Model MAE</span>
          <h3>{modelMAE.toFixed(2)}%</h3>
        </div>

        <div>
          <span>Baseline MAE</span>
          <h3>{baselineMAE.toFixed(2)}%</h3>
        </div>

        <div>
          <span>Training Samples</span>
          <h3>{p["Training Samples"] ?? "N/A"}</h3>
        </div>

        <div>
          <span>Testing Samples</span>
          <h3>{p["Testing Samples"] ?? "N/A"}</h3>
        </div>

      </div>

      <div className={`model-status ${modelBetter ? "model-good" : "model-warning"}`}>
        <AlertTriangle size={21} />

        <div>
          <strong>
            {modelBetter
              ? "Model outperforms baseline"
              : "Model has not outperformed baseline"}
          </strong>

          <p>
            {modelBetter
              ? "The model currently has a lower prediction error than the baseline."
              : `The model MAE is ${Math.abs(
                  modelMAE - baselineMAE
                ).toFixed(2)} percentage points higher than the baseline. Further improvement is needed.`}
          </p>
        </div>
      </div>

      {/* Risk Notice */}

      <div className="prediction-risk">
        <ShieldAlert size={21} />

        <div>
          <strong>Prediction Uncertainty</strong>

          <p>
            The estimated price range is {formatPrice(lowerPrice)} to{" "}
            {formatPrice(upperPrice)}. Actual market prices may move outside
            this range. The estimates should not be interpreted as
            statistically guaranteed confidence limits.
          </p>
        </div>
      </div>

      {/* Disclaimer */}

      <div className="prediction-disclaimer">
        <AlertTriangle size={20} />

        <div>
          <strong>Important Disclaimer</strong>

          <p>
            AI predictions are estimates based on historical market data.
            They are not guaranteed future prices. Actual market movements
            may differ significantly. This information should not be treated
            as investment advice.
          </p>
        </div>
      </div>

    </div>
  );
}

export default Prediction;