import { useNavigate } from "react-router-dom"; 
import "./Dashboard.css";
import { useEffect, useState } from "react";
import {
  Search,
  TrendingUp,
  TrendingDown,
  Activity,
  BrainCircuit,
  Wallet,
  BarChart3,
  RefreshCw,
  ArrowUpRight,
  Building2
} from "lucide-react";

import { getStocks } from "../services/api";

function Dashboard() {
  const [stocks, setStocks] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const fetchStocks = async (query = "") => {
    try {
      setLoading(true);
      setError("");

      const data = await getStocks(query);
      setStocks(data.stocks || []);

    } catch (err) {
      console.error(err);
      setError("Unable to connect to the stock server.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStocks();
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      fetchStocks(search);
    }, 400);

    return () => clearTimeout(timer);
  }, [search]);

  return (
    <div className="dashboard-page">

      <header className="dashboard-header">
        <div>
          <h1>Market Dashboard</h1>
          <p>Welcome to your Indian market research workspace.</p>
        </div>

        <button
          className="refresh-btn"
          onClick={() => fetchStocks(search)}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </header>

      {/* OVERVIEW CARDS */}

      <section className="overview-grid">

        <div className="overview-card">
          <div className="overview-icon"><Building2 /></div>
          <span>Stock Universe</span>
          <h2>{loading ? "..." : "2,429+"}</h2>
          <small>Listed NSE equity symbols in dataset</small>
        </div>

        <div className="overview-card">
          <div className="overview-icon"><BrainCircuit /></div>
          <span>AI Intelligence</span>
          <h2>Enabled</h2>
          <small>Machine learning analysis available</small>
        </div>

        <div className="overview-card">
          <div className="overview-icon"><Wallet /></div>
          <span>Portfolio Tools</span>
          <h2>Ready</h2>
          <small>Portfolio analysis and risk assessment</small>
        </div>

        <div className="overview-card">
          <div className="overview-icon"><Activity /></div>
          <span>Research Modules</span>
          <h2>Available</h2>
          <small>Stocks, funds and SIP analysis</small>
        </div>

      </section>

      {/* STOCK EXPLORER */}

      <section className="stock-section">

        <div className="stock-heading">
          <div>
            <h2>Explore Indian Stocks</h2>
            <p>Search companies from your NSE stock universe.</p>
          </div>
        </div>

        <div className="stock-search">
          <Search size={19} />

          <input
            type="text"
            placeholder="Search stock symbol or company name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        {error && <div className="error-message">{error}</div>}

        <div className="stock-table-wrapper">

          <table className="stock-table">

            <thead>
              <tr>
                <th>Company</th>
                <th>Symbol</th>
                <th>Series</th>
                <th>YFinance Symbol</th>
                <th>ISIN</th>
              </tr>
            </thead>

            <tbody>

              {loading ? (

                <tr>
                  <td colSpan="5" className="table-message">
                    Loading stocks...
                  </td>
                </tr>

              ) : stocks.length === 0 ? (

                <tr>
                  <td colSpan="5" className="table-message">
                    No stocks found.
                  </td>
                </tr>

              ) : (

                stocks.map((stock) => (

                  <tr
                    key={stock.SYMBOL}
                    onClick={() => navigate(`/stock/${stock.SYMBOL}`)}
                    className="clickable-stock-row"
                    >

                    <td className="company-cell">
                      <div className="company-icon">
                        {stock.SYMBOL?.slice(0, 1)}
                      </div>

                      <span>{stock["NAME OF COMPANY"]}</span>
                    </td>

                    <td className="symbol-cell">
                      {stock.SYMBOL}
                    </td>

                    <td>{stock.SERIES}</td>

                    <td>{stock.YFINANCE_SYMBOL}</td>

                    <td>{stock["ISIN NUMBER"]}</td>

                  </tr>

                ))

              )}

            </tbody>

          </table>

        </div>

        <div className="stock-footer">
          Showing {stocks.length} stocks from your API response.
        </div>

      </section>

      {/* RESEARCH MODULES */}

      <section className="research-section">

        <h2>Research & Intelligence</h2>

        <div className="research-grid">

          <div className="research-card">
            <TrendingUp />
            <h3>Technical Analysis</h3>
            <p>Study indicators, momentum and historical price trends.</p>
          </div>

          <div className="research-card">
            <BarChart3 />
            <h3>Fundamental Analysis</h3>
            <p>Explore company fundamentals and financial metrics.</p>
          </div>

          <div className="research-card">
            <BrainCircuit />
            <h3>AI Predictions</h3>
            <p>Explore machine-learning-based market forecasts.</p>
          </div>

          <div className="research-card">
            <Wallet />
            <h3>Portfolio Analysis</h3>
            <p>Evaluate allocation, returns and investment risk.</p>
          </div>

        </div>

      </section>

    </div>
  );
}

export default Dashboard;
