import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, useNavigate } from "react-router-dom";
import axios from "axios";
import { TrendingUp, TrendingDown, BarChart3, Activity, Clock, Search, Loader2, Home, Dashboard as DashboardIcon } from "lucide-react";
import Dashboard from "./components/Dashboard";
import StockDetail from "./components/StockDetail";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Navigation = () => {
  const navigate = useNavigate();
  
  return (
    <nav className="bg-white shadow-sm border-b border-blue-100">
      <div className="max-w-7xl mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-blue-600 rounded-lg">
              <BarChart3 className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">StockPulse India</h1>
              <p className="text-gray-600">AI-Powered Stock Trend Predictions</p>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            <button
              onClick={() => navigate('/')}
              className="flex items-center space-x-2 px-4 py-2 text-gray-700 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
            >
              <Home className="w-4 h-4" />
              <span>Home</span>
            </button>
            <button
              onClick={() => navigate('/dashboard')}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white hover:bg-blue-700 rounded-lg transition-colors"
            >
              <DashboardIcon className="w-4 h-4" />
              <span>Dashboard</span>
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
};

const StockPredictor = () => {
  const [stockSymbol, setStockSymbol] = useState("");
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [supportedStocks, setSupportedStocks] = useState([]);
  const [history, setHistory] = useState([]);
  const navigate = useNavigate();

  // Fetch supported stocks on component mount
  useEffect(() => {
    fetchSupportedStocks();
  }, []);

  const fetchSupportedStocks = async () => {
    try {
      const response = await axios.get(`${API}/supported-stocks`);
      setSupportedStocks(response.data.supported_stocks);
    } catch (err) {
      console.error("Error fetching supported stocks:", err);
    }
  };

  const handlePrediction = async (e) => {
    e.preventDefault();
    if (!stockSymbol.trim()) {
      setError("Please enter a stock symbol");
      return;
    }

    setLoading(true);
    setError("");
    setPrediction(null);

    try {
      const response = await axios.post(`${API}/predict-trend`, {
        stock_symbol: stockSymbol.toUpperCase()
      });
      
      setPrediction(response.data);
      
      // Fetch updated history
      fetchHistory(stockSymbol);
      
    } catch (err) {
      console.error("Prediction error:", err);
      setError(err.response?.data?.detail || "Failed to predict stock trend");
    } finally {
      setLoading(false);
    }
  };

  const fetchHistory = async (symbol) => {
    try {
      const response = await axios.get(`${API}/analysis-history/${symbol}`);
      setHistory(response.data.predictions.slice(0, 5)); // Show last 5 predictions
    } catch (err) {
      console.error("Error fetching history:", err);
    }
  };

  const getTrendColor = (score) => {
    if (score >= 3) return "text-green-600";
    if (score >= 1) return "text-green-400";
    if (score <= -3) return "text-red-600";
    if (score <= -1) return "text-red-400";
    return "text-gray-600";
  };

  const getTrendIcon = (score) => {
    if (score > 0) return <TrendingUp className="w-5 h-5" />;
    if (score < 0) return <TrendingDown className="w-5 h-5" />;
    return <Activity className="w-5 h-5" />;
  };

  const getTrendText = (score) => {
    if (score >= 4) return "Strong Bullish";
    if (score >= 2) return "Bullish";
    if (score >= 1) return "Weak Bullish";
    if (score <= -4) return "Strong Bearish";
    if (score <= -2) return "Bearish";
    if (score <= -1) return "Weak Bearish";
    return "Neutral";
  };

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR'
    }).format(price);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Hero Section with Dashboard Link */}
        <div className="text-center mb-12">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">Individual Stock Analysis</h2>
          <p className="text-xl text-gray-600 mb-6">Get detailed AI-powered predictions for any Indian stock</p>
          <button
            onClick={() => navigate('/dashboard')}
            className="inline-flex items-center space-x-2 px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors text-lg font-semibold"
          >
            <DashboardIcon className="w-5 h-5" />
            <span>View Full Market Dashboard</span>
          </button>
        </div>

        {/* Prediction Form */}
        <div className="bg-white rounded-2xl shadow-lg border border-blue-100 p-8 mb-8">
          <div className="text-center mb-8">
            <h3 className="text-2xl font-semibold text-gray-900 mb-2">Get Stock Trend Prediction</h3>
            <p className="text-gray-600">Enter an Indian stock symbol to get AI-powered trend analysis</p>
          </div>

          <form onSubmit={handlePrediction} className="max-w-md mx-auto">
            <div className="flex space-x-4">
              <div className="flex-1">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
                  <input
                    type="text"
                    value={stockSymbol}
                    onChange={(e) => setStockSymbol(e.target.value)}
                    placeholder="Enter stock symbol (e.g., RELIANCE, TCS)"
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                    disabled={loading}
                  />
                </div>
              </div>
              <button
                type="submit"
                disabled={loading}
                className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  "Predict"
                )}
              </button>
            </div>
          </form>

          {/* Popular Stocks */}
          <div className="mt-6">
            <p className="text-sm text-gray-600 text-center mb-3">Popular stocks:</p>
            <div className="flex flex-wrap justify-center gap-2">
              {supportedStocks.slice(0, 6).map((stock) => (
                <button
                  key={stock.symbol}
                  onClick={() => setStockSymbol(stock.symbol)}
                  className="px-3 py-1 text-sm bg-blue-100 text-blue-700 rounded-full hover:bg-blue-200 transition-colors"
                  disabled={loading}
                >
                  {stock.symbol}
                </button>
              ))}
            </div>
          </div>

          {error && (
            <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-xl">
              <p className="text-red-700 text-center">{error}</p>
            </div>
          )}
        </div>

        {/* Prediction Results */}
        {prediction && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
            {/* Trend Analysis */}
            <div className="bg-white rounded-2xl shadow-lg border border-blue-100 p-8">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-semibold text-gray-900">Trend Analysis</h3>
                <div className={`flex items-center space-x-2 ${getTrendColor(prediction.trend_score)}`}>
                  {getTrendIcon(prediction.trend_score)}
                  <span className="font-semibold">{getTrendText(prediction.trend_score)}</span>
                </div>
              </div>

              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Stock Symbol:</span>
                  <div className="flex items-center space-x-2">
                    <span className="font-semibold text-lg">{prediction.stock_symbol}</span>
                    <button
                      onClick={() => navigate(`/stock/${prediction.stock_symbol}`)}
                      className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs hover:bg-blue-200 transition-colors"
                    >
                      View Details
                    </button>
                  </div>
                </div>

                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Trend Score:</span>
                  <span className={`font-bold text-2xl ${getTrendColor(prediction.trend_score)}`}>
                    {prediction.trend_score > 0 ? '+' : ''}{prediction.trend_score}
                  </span>
                </div>

                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Confidence:</span>
                  <span className="font-semibold">
                    {(prediction.confidence * 100).toFixed(1)}%
                  </span>
                </div>

                <div className="mt-6">
                  <h4 className="font-semibold text-gray-900 mb-2">Analysis Summary:</h4>
                  <p className="text-gray-700 text-sm leading-relaxed">
                    {prediction.analysis_summary}
                  </p>
                </div>
              </div>
            </div>

            {/* Price Data */}
            <div className="bg-white rounded-2xl shadow-lg border border-blue-100 p-8">
              <h3 className="text-xl font-semibold text-gray-900 mb-6">Price Data</h3>
              
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Current Price:</span>
                  <span className="font-bold text-xl text-gray-900">
                    {formatPrice(prediction.ohlc_data.current_price)}
                  </span>
                </div>

                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Price Change:</span>
                  <span className={`font-semibold ${
                    prediction.ohlc_data.price_change >= 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {prediction.ohlc_data.price_change >= 0 ? '+' : ''}
                    {prediction.ohlc_data.price_change_pct.toFixed(2)}%
                  </span>
                </div>

                <div className="flex justify-between items-center">
                  <span className="text-gray-600">5-Day SMA:</span>
                  <span className="font-semibold">
                    {formatPrice(prediction.ohlc_data.sma_5)}
                  </span>
                </div>

                <div className="flex justify-between items-center">
                  <span className="text-gray-600">20-Day SMA:</span>
                  <span className="font-semibold">
                    {formatPrice(prediction.ohlc_data.sma_20)}
                  </span>
                </div>

                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Volume Ratio:</span>
                  <span className="font-semibold">
                    {prediction.ohlc_data.volume_ratio.toFixed(2)}x
                  </span>
                </div>

                <div className="mt-6 p-4 bg-gray-50 rounded-xl">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">52W High:</span>
                    <span className="font-semibold text-green-600">
                      {formatPrice(prediction.ohlc_data.high_52w)}
                    </span>
                  </div>
                  <div className="flex justify-between text-sm mt-1">
                    <span className="text-gray-600">52W Low:</span>
                    <span className="font-semibold text-red-600">
                      {formatPrice(prediction.ohlc_data.low_52w)}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* News Analysis */}
        {prediction && prediction.news_sentiment.articles_count > 0 && (
          <div className="bg-white rounded-2xl shadow-lg border border-blue-100 p-8 mb-8">
            <h3 className="text-xl font-semibold text-gray-900 mb-6">Recent News Analysis</h3>
            <div className="space-y-4">
              {prediction.news_sentiment.articles.slice(0, 3).map((article, index) => (
                <div key={index} className="border-l-4 border-blue-500 pl-4 py-2">
                  <h4 className="font-semibold text-gray-900 mb-1">{article.title}</h4>
                  <p className="text-gray-600 text-sm">{article.description}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Historical Predictions */}
        {history.length > 0 && (
          <div className="bg-white rounded-2xl shadow-lg border border-blue-100 p-8">
            <div className="flex items-center space-x-2 mb-6">
              <Clock className="w-5 h-5 text-gray-600" />
              <h3 className="text-xl font-semibold text-gray-900">Recent Predictions</h3>
            </div>
            
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="text-left py-2 text-gray-600">Date</th>
                    <th className="text-left py-2 text-gray-600">Trend Score</th>
                    <th className="text-left py-2 text-gray-600">Confidence</th>
                    <th className="text-left py-2 text-gray-600">Price</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {history.map((item, index) => (
                    <tr key={index}>
                      <td className="py-3 text-sm text-gray-600">
                        {new Date(item.timestamp).toLocaleDateString('en-IN')}
                      </td>
                      <td className={`py-3 font-semibold ${getTrendColor(item.trend_score)}`}>
                        {item.trend_score > 0 ? '+' : ''}{item.trend_score}
                      </td>
                      <td className="py-3 text-sm">
                        {(item.confidence * 100).toFixed(1)}%
                      </td>
                      <td className="py-3 text-sm font-semibold">
                        {formatPrice(item.ohlc_data.current_price)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

function App() {
  return (
    <BrowserRouter>
      <div className="App">
        <Navigation />
        <Routes>
          <Route path="/" element={<StockPredictor />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/stock/:symbol" element={<StockDetail />} />
        </Routes>
        
        {/* Footer */}
        <footer className="bg-white border-t border-blue-100 mt-16">
          <div className="max-w-7xl mx-auto px-4 py-8">
            <div className="text-center text-gray-600">
              <p className="mb-2">StockPulse India - AI-Powered Stock Analysis</p>
              <p className="text-sm">Disclaimer: This is for educational purposes only. Not financial advice.</p>
            </div>
          </div>
        </footer>
      </div>
    </BrowserRouter>
  );
}

export default App;