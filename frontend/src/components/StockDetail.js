import React, { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import axios from "axios";
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from "recharts";
import {
  ArrowLeft,
  TrendingUp,
  TrendingDown,
  Activity,
  BarChart3,
  Calendar,
  RefreshCw,
  DollarSign,
  Target,
  Volume2
} from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const StockDetail = () => {
  const { symbol } = useParams();
  const navigate = useNavigate();
  const [stockData, setStockData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [activeChart, setActiveChart] = useState("price");
  const [period, setPeriod] = useState("3M");

  useEffect(() => {
    if (symbol) {
      fetchStockDetail();
    }
  }, [symbol, period]);

  const fetchStockDetail = async () => {
    try {
      setLoading(true);
      setError("");
      const response = await axios.get(`${API}/stock-history/${symbol}?period=${period}`);
      setStockData(response.data);
    } catch (err) {
      console.error("Stock detail fetch error:", err);
      setError("Failed to fetch stock details");
    } finally {
      setLoading(false);
    }
  };

  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR'
    }).format(price);
  };

  const formatNumber = (num) => {
    if (num >= 10000000) return (num / 10000000).toFixed(1) + 'Cr';
    if (num >= 100000) return (num / 100000).toFixed(1) + 'L';
    return num.toLocaleString('en-IN');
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

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-4 border border-gray-200 rounded-lg shadow-lg">
          <p className="font-semibold">{`Date: ${label}`}</p>
          {payload.map((entry, index) => (
            <p key={index} style={{ color: entry.color }}>
              {`${entry.name}: ${
                entry.name === 'Price' ? formatPrice(entry.value) :
                entry.name === 'Volume' ? formatNumber(entry.value) :
                entry.value
              }`}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
        <div className="max-w-7xl mx-auto px-4 py-8">
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <div className="flex items-center justify-center space-x-3">
              <RefreshCw className="w-6 h-6 animate-spin text-blue-600" />
              <span className="text-lg text-gray-600">Loading stock details...</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !stockData) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
        <div className="max-w-7xl mx-auto px-4 py-8">
          <div className="bg-red-50 border border-red-200 rounded-2xl p-8">
            <p className="text-red-700 text-center">{error || "Stock not found"}</p>
            <div className="text-center mt-4">
              <button
                onClick={() => navigate('/dashboard')}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
              >
                Back to Dashboard
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const { current_data, historical_data } = stockData;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-center space-x-4 mb-8">
          <button
            onClick={() => navigate('/dashboard')}
            className="p-2 bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow border border-blue-100"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{current_data.symbol}</h1>
            <p className="text-gray-600">{current_data.name}</p>
          </div>
        </div>

        {/* Current Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-xl shadow-lg p-6 border border-blue-100">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-blue-100 rounded-lg">
                <DollarSign className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <p className="text-sm text-gray-600">Current Price</p>
                <p className="text-2xl font-bold text-gray-900">
                  {formatPrice(current_data.current_price)}
                </p>
                <p className={`text-sm font-semibold ${
                  current_data.price_change_pct >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {current_data.price_change_pct >= 0 ? '+' : ''}{current_data.price_change_pct.toFixed(2)}%
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-6 border border-blue-100">
            <div className="flex items-center space-x-3">
              <div className={`p-2 rounded-lg ${getTrendColor(current_data.trend_score)} bg-opacity-10`}>
                {getTrendIcon(current_data.trend_score)}
              </div>
              <div>
                <p className="text-sm text-gray-600">Trend Score</p>
                <p className={`text-2xl font-bold ${getTrendColor(current_data.trend_score)}`}>
                  {current_data.trend_score > 0 ? '+' : ''}{current_data.trend_score}
                </p>
                <p className="text-sm text-gray-600">
                  {getTrendText(current_data.trend_score)}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-6 border border-blue-100">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-green-100 rounded-lg">
                <Target className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <p className="text-sm text-gray-600">Confidence</p>
                <p className="text-2xl font-bold text-green-600">
                  {(current_data.confidence * 100).toFixed(1)}%
                </p>
                <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                  <div
                    className="bg-green-600 h-2 rounded-full"
                    style={{ width: `${current_data.confidence * 100}%` }}
                  ></div>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-6 border border-blue-100">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-purple-100 rounded-lg">
                <Volume2 className="w-6 h-6 text-purple-600" />
              </div>
              <div>
                <p className="text-sm text-gray-600">Volume Ratio</p>
                <p className="text-2xl font-bold text-purple-600">
                  {current_data.volume_ratio.toFixed(2)}x
                </p>
                <p className="text-sm text-gray-600">vs Avg Volume</p>
              </div>
            </div>
          </div>
        </div>

        {/* Chart Controls */}
        <div className="bg-white rounded-2xl shadow-lg border border-blue-100 p-6 mb-8">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center space-x-2">
              <Calendar className="w-5 h-5 text-gray-600" />
              <span className="text-sm font-semibold text-gray-700">Time Period:</span>
              <div className="flex space-x-2">
                {['1W', '1M', '3M', '6M', '1Y'].map((p) => (
                  <button
                    key={p}
                    onClick={() => setPeriod(p)}
                    className={`px-3 py-1 rounded-lg text-sm font-semibold transition-colors ${
                      period === p 
                        ? 'bg-blue-600 text-white' 
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {p}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex items-center space-x-2">
              <BarChart3 className="w-5 h-5 text-gray-600" />
              <span className="text-sm font-semibold text-gray-700">Chart Type:</span>
              <div className="flex space-x-2">
                {[
                  { key: 'price', label: 'Price' },
                  { key: 'trend', label: 'Trend' },
                  { key: 'confidence', label: 'Confidence' },
                  { key: 'volume', label: 'Volume' }
                ].map((chart) => (
                  <button
                    key={chart.key}
                    onClick={() => setActiveChart(chart.key)}
                    className={`px-3 py-1 rounded-lg text-sm font-semibold transition-colors ${
                      activeChart === chart.key 
                        ? 'bg-blue-600 text-white' 
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {chart.label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Charts */}
        <div className="bg-white rounded-2xl shadow-lg border border-blue-100 p-8 mb-8">
          <div className="h-96">
            <ResponsiveContainer width="100%" height="100%">
              {activeChart === 'price' && (
                <AreaChart data={historical_data}>
                  <defs>
                    <linearGradient id="priceGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#3B82F6" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis 
                    dataKey="date" 
                    stroke="#6B7280"
                    fontSize={12}
                    tickFormatter={(value) => new Date(value).toLocaleDateString('en-IN', { month: 'short', day: 'numeric' })}
                  />
                  <YAxis 
                    stroke="#6B7280"
                    fontSize={12}
                    tickFormatter={(value) => `₹${value}`}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Area
                    type="monotone"
                    dataKey="price"
                    stroke="#3B82F6"
                    strokeWidth={2}
                    fill="url(#priceGradient)"
                    name="Price"
                  />
                </AreaChart>
              )}

              {activeChart === 'trend' && (
                <LineChart data={historical_data}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis 
                    dataKey="date" 
                    stroke="#6B7280"
                    fontSize={12}
                    tickFormatter={(value) => new Date(value).toLocaleDateString('en-IN', { month: 'short', day: 'numeric' })}
                  />
                  <YAxis 
                    stroke="#6B7280"
                    fontSize={12}
                    domain={[-5, 5]}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Line
                    type="monotone"
                    dataKey="trend_score"
                    stroke="#10B981"
                    strokeWidth={3}
                    dot={{ fill: '#10B981', strokeWidth: 2, r: 4 }}
                    name="Trend Score"
                  />
                </LineChart>
              )}

              {activeChart === 'confidence' && (
                <AreaChart data={historical_data}>
                  <defs>
                    <linearGradient id="confidenceGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#F59E0B" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#F59E0B" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis 
                    dataKey="date" 
                    stroke="#6B7280"
                    fontSize={12}
                    tickFormatter={(value) => new Date(value).toLocaleDateString('en-IN', { month: 'short', day: 'numeric' })}
                  />
                  <YAxis 
                    stroke="#6B7280"
                    fontSize={12}
                    domain={[0, 1]}
                    tickFormatter={(value) => `${(value * 100).toFixed(0)}%`}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Area
                    type="monotone"
                    dataKey="confidence"
                    stroke="#F59E0B"
                    strokeWidth={2}
                    fill="url(#confidenceGradient)"
                    name="Confidence"
                  />
                </AreaChart>
              )}

              {activeChart === 'volume' && (
                <BarChart data={historical_data}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis 
                    dataKey="date" 
                    stroke="#6B7280"
                    fontSize={12}
                    tickFormatter={(value) => new Date(value).toLocaleDateString('en-IN', { month: 'short', day: 'numeric' })}
                  />
                  <YAxis 
                    stroke="#6B7280"
                    fontSize={12}
                    tickFormatter={(value) => formatNumber(value)}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar
                    dataKey="volume"
                    fill="#8B5CF6"
                    name="Volume"
                    radius={[2, 2, 0, 0]}
                  />
                </BarChart>
              )}
            </ResponsiveContainer>
          </div>
        </div>

        {/* 52 Week Range */}
        <div className="bg-white rounded-2xl shadow-lg border border-blue-100 p-8">
          <h3 className="text-xl font-semibold text-gray-900 mb-6">52-Week Price Range</h3>
          
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Current Price</span>
              <span className="font-bold text-lg">{formatPrice(current_data.current_price)}</span>
            </div>
            
            <div className="relative">
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div
                  className="bg-gradient-to-r from-red-500 to-green-500 h-3 rounded-full relative"
                  style={{ width: '100%' }}
                >
                  <div
                    className="absolute top-0 w-1 h-3 bg-blue-600 rounded-full transform -translate-x-1/2"
                    style={{
                      left: `${((current_data.current_price - current_data.low_52w) / 
                              (current_data.high_52w - current_data.low_52w)) * 100}%`
                    }}
                  ></div>
                </div>
              </div>
              
              <div className="flex justify-between mt-2">
                <div className="text-center">
                  <p className="text-sm text-gray-600">52W Low</p>
                  <p className="font-bold text-red-600">{formatPrice(current_data.low_52w)}</p>
                </div>
                <div className="text-center">
                  <p className="text-sm text-gray-600">52W High</p>
                  <p className="font-bold text-green-600">{formatPrice(current_data.high_52w)}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StockDetail;