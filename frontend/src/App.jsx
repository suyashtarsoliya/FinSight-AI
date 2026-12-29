
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import Dashboard from "./components/Dashboard";
import StockAnalysis from "./pages/StockAnalysis";
import TechnicalAnalysis from "./pages/TechnicalAnalysis";
import Prediction from "./pages/Prediction";
import {
  TrendingUp,
  BrainCircuit,
  ChartNoAxesCombined,
  ShieldCheck,
  ArrowRight,
  Menu,
  Search,
  Activity,
  Wallet,
  BarChart3,
  Sparkles
} from "lucide-react";

import "./App.css";

function Home() {
  return (
    <div className="app">

      {/* NAVBAR */}
      <nav className="navbar">
        <div className="logo">
          <div className="logo-icon">
            <TrendingUp size={24} />
          </div>
          <span>FinSight<span className="green"> AI</span></span>
        </div>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#features">Features</a>
          <a href="#markets">Markets</a>
          <a href="#about">About</a>
        </div>

        <div className="nav-actions">
          <button className="login-btn">Log in</button>
          <button className="signup-btn">Get Started <ArrowRight size={16} /></button>
        </div>

        <Menu className="mobile-menu" />
      </nav>

      {/* HERO SECTION */}
      <section className="hero" id="home">

        <div className="hero-content">

          <div className="badge">
            <Sparkles size={15} />
            AI-Powered Financial Intelligence
          </div>

          <h1>
            Invest Smarter.
            <br />
            <span className="gradient-text">See Beyond.</span>
          </h1>

          <p>
            Make informed investment decisions with intelligent
            stock analysis, AI-powered predictions and advanced
            portfolio insights — all in one platform.
          </p>

          <div className="hero-buttons">
            <Link to="/dashboard" className="primary-btn">
              Explore Dashboard <ArrowRight size={18} />
            </Link>

            <button className="secondary-btn">
              Discover Features
            </button>
          </div>

          <div className="trust-line">
            <ShieldCheck size={17} />
            Built for smarter Indian market research
          </div>

        </div>

        {/* DASHBOARD PREVIEW */}
        <div className="hero-visual">

          <div className="preview-card">

            <div className="preview-header">
              <div>
                <span className="muted">Portfolio Overview</span>
                <h2>Market Insights</h2>
              </div>

              <span className="live-badge">
                <span className="live-dot"></span>
                LIVE UI PREVIEW
              </span>
            </div>

            <div className="portfolio-value">
              ₹12,45,680
            </div>

            <div className="positive">
              +8.42% <span className="muted">illustrative return</span>
            </div>

            <div className="chart-placeholder">
              <svg viewBox="0 0 500 170" preserveAspectRatio="none">
                <defs>
                  <linearGradient id="chartFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#16c784" stopOpacity=".3" />
                    <stop offset="100%" stopColor="#16c784" stopOpacity="0" />
                  </linearGradient>
                </defs>

                <path
                  d="M0 140 C35 125 45 135 75 105 S125 120 155 85 S205 100 235 65 S285 95 320 55 S370 75 405 35 S465 55 500 12 L500 170 L0 170 Z"
                  fill="url(#chartFill)"
                />

                <path
                  d="M0 140 C35 125 45 135 75 105 S125 120 155 85 S205 100 235 65 S285 95 320 55 S370 75 405 35 S465 55 500 12"
                  fill="none"
                  stroke="#16c784"
                  strokeWidth="3"
                />
              </svg>
            </div>

            <div className="preview-stats">
              <div>
                <span className="muted">AI Analysis</span>
                <strong><BrainCircuit size={17} /> Enabled</strong>
              </div>

              <div>
                <span className="muted">Market Trend</span>
                <strong className="positive">Bullish</strong>
              </div>

              <div>
                <span className="muted">Risk Analysis</span>
                <strong>Available</strong>
              </div>
            </div>

            <p className="disclaimer">
              Illustrative interface data — not live market data.
            </p>

          </div>

        </div>
      </section>

      {/* FEATURES */}
      <section className="features" id="features">

        <div className="section-heading">
          <span className="section-label">OUR CAPABILITIES</span>
          <h2>Everything you need to invest smarter.</h2>
          <p>Powerful financial tools combined with intelligent analysis.</p>
        </div>

        <div className="feature-grid">

          <div className="feature-card">
            <div className="feature-icon"><Search /></div>
            <h3>Stock Analysis</h3>
            <p>Explore Indian stocks with historical data, technical indicators and fundamental insights.</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon"><BrainCircuit /></div>
            <h3>AI Predictions</h3>
            <p>Explore machine-learning-based stock forecasts and potential market scenarios.</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon"><Wallet /></div>
            <h3>Portfolio Analysis</h3>
            <p>Understand portfolio allocation, risk exposure and investment performance.</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon"><ChartNoAxesCombined /></div>
            <h3>Mutual Funds</h3>
            <p>Research mutual funds, compare performance and explore historical returns.</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon"><Activity /></div>
            <h3>SIP Simulator</h3>
            <p>Simulate systematic investments and explore different return scenarios.</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon"><BarChart3 /></div>
            <h3>Risk Intelligence</h3>
            <p>Evaluate volatility, drawdowns and other important investment risk measures.</p>
          </div>

        </div>
      </section>

      {/* FOOTER */}
      <footer id="about">
        <div className="logo">
          <TrendingUp size={22} />
          <span>FinSight<span className="green"> AI</span></span>
        </div>

        <p>Smarter insights. Better-informed decisions.</p>

        <span className="copyright">
          © 2026 FinSight AI. All rights reserved.
        </span>
      </footer>

    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        
        <Route path="/" element={<Home />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/stock/:symbol" element={<StockAnalysis />} />
        <Route
          path="/stock/:symbol/technical"
          element={<TechnicalAnalysis />}
          
        />
        <Route
          path="/stock/:symbol/prediction"
          element={<Prediction />}
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;