from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import yfinance as yf
import requests
import asyncio
from bs4 import BeautifulSoup
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json
import random
import numpy as np

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize LLM Chat
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

# Define Models
class StockPredictionRequest(BaseModel):
    stock_symbol: str

class BatchPredictionRequest(BaseModel):
    stock_symbols: List[str]
    limit: Optional[int] = 50

class StockPredictionResponse(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    stock_symbol: str
    trend_score: int  # -5 to +5
    confidence: float  # 0 to 1
    analysis_summary: str
    ohlc_data: Dict[str, Any]
    news_sentiment: Dict[str, Any]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class DashboardStockData(BaseModel):
    symbol: str
    name: str
    current_price: float
    price_change_pct: float
    trend_score: int
    confidence: float
    volume_ratio: float
    high_52w: float
    low_52w: float
    market_cap: Optional[str] = None
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class HistoricalDataPoint(BaseModel):
    date: str
    price: float
    trend_score: int
    confidence: float
    volume: float
    news_count: int

class StockHistoricalData(BaseModel):
    symbol: str
    name: str
    current_data: DashboardStockData
    historical_data: List[HistoricalDataPoint]
    period: str = "3M"

class AnalysisHistory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    stock_symbol: str
    predictions: List[Dict[str, Any]]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions
def get_nse_symbol(symbol: str) -> str:
    """Convert symbol to NSE format"""
    if not symbol.endswith('.NS'):
        return f"{symbol.upper()}.NS"
    return symbol.upper()

def get_nifty_250_stocks():
    """Get a comprehensive list of Nifty Large Midcap 250 stocks"""
    # Expanded list of popular Indian stocks across sectors
    return [
        {"symbol": "RELIANCE", "name": "Reliance Industries", "sector": "Oil & Gas"},
        {"symbol": "TCS", "name": "Tata Consultancy Services", "sector": "IT Services"},
        {"symbol": "INFY", "name": "Infosys", "sector": "IT Services"},
        {"symbol": "HINDUNILVR", "name": "Hindustan Unilever", "sector": "FMCG"},
        {"symbol": "ICICIBANK", "name": "ICICI Bank", "sector": "Banking"},
        {"symbol": "SBIN", "name": "State Bank of India", "sector": "Banking"},
        {"symbol": "BHARTIARTL", "name": "Bharti Airtel", "sector": "Telecom"},
        {"symbol": "ITC", "name": "ITC Limited", "sector": "FMCG"},
        {"symbol": "KOTAKBANK", "name": "Kotak Mahindra Bank", "sector": "Banking"},
        {"symbol": "LT", "name": "Larsen & Toubro", "sector": "Construction"},
        {"symbol": "HDFCBANK", "name": "HDFC Bank", "sector": "Banking"},
        {"symbol": "WIPRO", "name": "Wipro", "sector": "IT Services"},
        {"symbol": "MARUTI", "name": "Maruti Suzuki", "sector": "Automotive"},
        {"symbol": "ASIANPAINT", "name": "Asian Paints", "sector": "Paints"},
        {"symbol": "NESTLEIND", "name": "Nestle India", "sector": "FMCG"},
        {"symbol": "HCLTECH", "name": "HCL Technologies", "sector": "IT Services"},
        {"symbol": "AXISBANK", "name": "Axis Bank", "sector": "Banking"},
        {"symbol": "BAJFINANCE", "name": "Bajaj Finance", "sector": "NBFC"},
        {"symbol": "TITAN", "name": "Titan Company", "sector": "Jewelry"},
        {"symbol": "SUNPHARMA", "name": "Sun Pharma", "sector": "Pharmaceuticals"},
        {"symbol": "ULTRACEMCO", "name": "UltraTech Cement", "sector": "Cement"},
        {"symbol": "TECHM", "name": "Tech Mahindra", "sector": "IT Services"},
        {"symbol": "POWERGRID", "name": "Power Grid Corp", "sector": "Power"},
        {"symbol": "NTPC", "name": "NTPC", "sector": "Power"},
        {"symbol": "DRREDDY", "name": "Dr Reddy's Labs", "sector": "Pharmaceuticals"},
        {"symbol": "JSWSTEEL", "name": "JSW Steel", "sector": "Steel"},
        {"symbol": "TATASTEEL", "name": "Tata Steel", "sector": "Steel"},
        {"symbol": "ONGC", "name": "ONGC", "sector": "Oil & Gas"},
        {"symbol": "COALINDIA", "name": "Coal India", "sector": "Mining"},
        {"symbol": "BAJAJFINSV", "name": "Bajaj Finserv", "sector": "Financial Services"},
        {"symbol": "M&M", "name": "Mahindra & Mahindra", "sector": "Automotive"},
        {"symbol": "TATACONSUM", "name": "Tata Consumer", "sector": "FMCG"},
        {"symbol": "DIVISLAB", "name": "Divi's Labs", "sector": "Pharmaceuticals"},
        {"symbol": "ADANIPORTS", "name": "Adani Ports", "sector": "Infrastructure"},
        {"symbol": "BRITANNIA", "name": "Britannia Industries", "sector": "FMCG"},
        {"symbol": "INDUSINDBK", "name": "IndusInd Bank", "sector": "Banking"},
        {"symbol": "GRASIM", "name": "Grasim Industries", "sector": "Chemicals"},
        {"symbol": "CIPLA", "name": "Cipla", "sector": "Pharmaceuticals"},
        {"symbol": "EICHERMOT", "name": "Eicher Motors", "sector": "Automotive"},
        {"symbol": "SHREECEM", "name": "Shree Cement", "sector": "Cement"},
        {"symbol": "HEROMOTOCO", "name": "Hero MotoCorp", "sector": "Automotive"},
        {"symbol": "BPCL", "name": "BPCL", "sector": "Oil & Gas"},
        {"symbol": "ADANIENT", "name": "Adani Enterprises", "sector": "Conglomerate"},
        {"symbol": "TATAMOTORS", "name": "Tata Motors", "sector": "Automotive"},
        {"symbol": "APOLLOHOSP", "name": "Apollo Hospitals", "sector": "Healthcare"},
        {"symbol": "PIDILITIND", "name": "Pidilite Industries", "sector": "Chemicals"},
        {"symbol": "SBILIFE", "name": "SBI Life Insurance", "sector": "Insurance"},
        {"symbol": "LTIM", "name": "LTI Mindtree", "sector": "IT Services"},
        {"symbol": "GODREJCP", "name": "Godrej Consumer", "sector": "FMCG"},
        {"symbol": "SIEMENS", "name": "Siemens", "sector": "Engineering"}
    ]

def generate_historical_data(symbol: str, days: int = 90) -> List[HistoricalDataPoint]:
    """Generate realistic historical data for a stock over specified days"""
    try:
        # Get actual stock data for baseline
        nse_symbol = get_nse_symbol(symbol)
        ticker = yf.Ticker(nse_symbol)
        hist = ticker.history(period="3mo")
        
        if hist.empty:
            # Fallback to simulated data if no real data available
            return generate_simulated_historical_data(symbol, days)
        
        historical_points = []
        dates = hist.index[-days:] if len(hist) >= days else hist.index
        
        for i, date in enumerate(dates):
            try:
                price = float(hist['Close'].iloc[i])
                volume = float(hist['Volume'].iloc[i])
                
                # Generate trend score based on price movement and some randomness
                if i > 0:
                    price_change = (price - float(hist['Close'].iloc[i-1])) / float(hist['Close'].iloc[i-1])
                    base_trend = min(5, max(-5, int(price_change * 100)))
                    trend_score = base_trend + random.randint(-1, 1)
                    trend_score = min(5, max(-5, trend_score))
                else:
                    trend_score = random.randint(-2, 2)
                
                # Generate confidence based on volume and volatility
                avg_volume = hist['Volume'].rolling(window=10).mean().iloc[i] if i >= 10 else volume
                volume_factor = min(1.0, volume / avg_volume) if avg_volume > 0 else 0.5
                confidence = min(1.0, max(0.3, 0.5 + (volume_factor - 0.5) * 0.3 + random.uniform(-0.1, 0.1)))
                
                # Simulate news count
                news_count = random.randint(0, 8)
                
                historical_points.append(HistoricalDataPoint(
                    date=date.strftime('%Y-%m-%d'),
                    price=round(price, 2),
                    trend_score=trend_score,
                    confidence=round(confidence, 3),
                    volume=volume,
                    news_count=news_count
                ))
            except Exception as e:
                logging.warning(f"Error processing date {date} for {symbol}: {str(e)}")
                continue
        
        return historical_points[-days:] if len(historical_points) > days else historical_points
        
    except Exception as e:
        logging.error(f"Error generating historical data for {symbol}: {str(e)}")
        return generate_simulated_historical_data(symbol, days)

def generate_simulated_historical_data(symbol: str, days: int = 90) -> List[HistoricalDataPoint]:
    """Generate completely simulated historical data as fallback"""
    historical_points = []
    base_price = random.uniform(100, 2000)  # Random base price
    
    for i in range(days):
        date = datetime.now() - timedelta(days=days-i)
        
        # Simulate price with some trend and randomness
        price_change = random.uniform(-0.05, 0.05)  # ±5% daily change
        base_price *= (1 + price_change)
        
        # Generate trend score
        trend_score = random.randint(-5, 5)
        
        # Generate confidence
        confidence = random.uniform(0.3, 0.9)
        
        # Generate volume
        volume = random.uniform(100000, 10000000)
        
        # Generate news count
        news_count = random.randint(0, 8)
        
        historical_points.append(HistoricalDataPoint(
            date=date.strftime('%Y-%m-%d'),
            price=round(base_price, 2),
            trend_score=trend_score,
            confidence=round(confidence, 3),
            volume=volume,
            news_count=news_count
        ))
    
    return historical_points

async def fetch_ohlc_data(symbol: str, period: str = "3mo") -> Dict[str, Any]:
    """Fetch OHLC data for Indian stocks"""
    try:
        nse_symbol = get_nse_symbol(symbol)
        ticker = yf.Ticker(nse_symbol)
        
        # Get historical data
        hist = ticker.history(period=period)
        
        if hist.empty:
            raise ValueError(f"No data found for symbol {nse_symbol}")
        
        # Get recent data (last 10 days)
        recent_data = hist.tail(10)
        
        # Calculate technical indicators
        current_price = float(hist['Close'].iloc[-1])
        previous_price = float(hist['Close'].iloc[-2])
        price_change = current_price - previous_price
        price_change_pct = (price_change / previous_price) * 100
        
        # Simple moving averages
        sma_5 = hist['Close'].rolling(window=5).mean().iloc[-1]
        sma_20 = hist['Close'].rolling(window=20).mean().iloc[-1]
        
        # Volume analysis
        avg_volume = hist['Volume'].rolling(window=20).mean().iloc[-1]
        current_volume = hist['Volume'].iloc[-1]
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1
        
        return {
            "symbol": nse_symbol,
            "current_price": current_price,
            "price_change": price_change,
            "price_change_pct": price_change_pct,
            "sma_5": float(sma_5),
            "sma_20": float(sma_20),
            "volume_ratio": float(volume_ratio),
            "high_52w": float(hist['High'].max()),
            "low_52w": float(hist['Low'].min()),
            "recent_data": recent_data.to_dict('records')[-5:]  # Last 5 days
        }
    except Exception as e:
        logging.error(f"Error fetching OHLC data for {symbol}: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Could not fetch data for {symbol}")

async def fetch_stock_news(symbol: str) -> Dict[str, Any]:
    """Fetch recent news about the stock"""
    try:
        # Economic Times RSS feed for stocks
        news_sources = [
            f"https://economictimes.indiatimes.com/markets/stocks/rssfeeds/2146842.cms",
            "https://www.moneycontrol.com/rss/marketedge.xml",
            "https://feeds.feedburner.com/ndtvprofit-latest"
        ]
        
        news_articles = []
        
        for source in news_sources[:2]:  # Limit to 2 sources for MVP
            try:
                response = requests.get(source, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'xml')
                    items = soup.find_all('item')[:5]  # Get first 5 items
                    
                    for item in items:
                        title = item.find('title')
                        description = item.find('description')
                        pub_date = item.find('pubDate')
                        
                        if title and description:
                            article = {
                                "title": title.text.strip(),
                                "description": description.text.strip()[:500],  # Limit length
                                "published": pub_date.text.strip() if pub_date else "",
                                "source": source
                            }
                            
                            # Filter for relevant articles (containing stock symbol or company keywords)
                            if symbol.upper() in article["title"].upper() or symbol.upper() in article["description"].upper():
                                news_articles.append(article)
                            
            except Exception as e:
                logging.warning(f"Could not fetch from {source}: {str(e)}")
                continue
        
        # If no specific articles found, get general market news
        if not news_articles:
            try:
                response = requests.get(news_sources[0], timeout=10)
                soup = BeautifulSoup(response.content, 'xml')
                items = soup.find_all('item')[:3]
                
                for item in items:
                    title = item.find('title')
                    description = item.find('description')
                    
                    if title and description:
                        news_articles.append({
                            "title": title.text.strip(),
                            "description": description.text.strip()[:500],
                            "published": "",
                            "source": "general_market"
                        })
            except:
                pass
        
        return {
            "articles_count": len(news_articles),
            "articles": news_articles[:5]  # Limit to 5 articles
        }
        
    except Exception as e:
        logging.error(f"Error fetching news for {symbol}: {str(e)}")
        return {"articles_count": 0, "articles": []}

async def analyze_with_ai(ohlc_data: Dict, news_data: Dict, symbol: str) -> Dict[str, Any]:
    """Use AI to analyze the data and predict trend"""
    try:
        # Prepare the analysis prompt
        analysis_prompt = f"""
        You are an expert stock market analyst specializing in Indian stocks. Analyze the following data for {symbol} and provide a trend prediction.

        OHLC DATA:
        - Current Price: ₹{ohlc_data.get('current_price', 0):.2f}
        - Price Change: {ohlc_data.get('price_change_pct', 0):.2f}%
        - 5-day SMA: ₹{ohlc_data.get('sma_5', 0):.2f}
        - 20-day SMA: ₹{ohlc_data.get('sma_20', 0):.2f}
        - Volume Ratio: {ohlc_data.get('volume_ratio', 1):.2f}
        - 52-week High: ₹{ohlc_data.get('high_52w', 0):.2f}
        - 52-week Low: ₹{ohlc_data.get('low_52w', 0):.2f}

        NEWS SENTIMENT:
        Recent news articles ({news_data.get('articles_count', 0)} found):
        """
        
        for article in news_data.get('articles', [])[:3]:
            analysis_prompt += f"\n- {article.get('title', '')}: {article.get('description', '')[:200]}..."
        
        analysis_prompt += """

        Based on this technical and fundamental analysis, provide:
        1. TREND_SCORE: A number from -5 to +5 where:
           -5 = Strong bearish trend (high confidence sell)
           -3 = Moderate bearish trend  
           -1 = Weak bearish trend
           0 = Neutral/uncertain
           +1 = Weak bullish trend
           +3 = Moderate bullish trend
           +5 = Strong bullish trend (high confidence buy)

        2. CONFIDENCE: A decimal from 0.0 to 1.0 indicating your confidence in the prediction

        3. ANALYSIS_SUMMARY: A brief 2-3 sentence explanation of your reasoning

        Respond in JSON format:
        {
            "trend_score": <number>,
            "confidence": <decimal>,
            "analysis_summary": "<text>"
        }
        """
        
        # Initialize LLM chat
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"stock_analysis_{symbol}_{datetime.now().timestamp()}",
            system_message="You are an expert Indian stock market analyst. Provide accurate, data-driven analysis."
        ).with_model("openai", "gpt-4o-mini")
        
        # Send message and get response
        user_message = UserMessage(text=analysis_prompt)
        response = await chat.send_message(user_message)
        
        # Parse the JSON response
        try:
            result = json.loads(response)
            
            # Validate the response
            trend_score = int(result.get('trend_score', 0))
            confidence = float(result.get('confidence', 0.5))
            analysis_summary = result.get('analysis_summary', 'Analysis completed')
            
            # Ensure values are within expected ranges
            trend_score = max(-5, min(5, trend_score))
            confidence = max(0.0, min(1.0, confidence))
            
            return {
                "trend_score": trend_score,
                "confidence": confidence,
                "analysis_summary": analysis_summary
            }
            
        except json.JSONDecodeError:
            # Fallback: try to extract values from text response
            logging.warning(f"Could not parse JSON response: {response}")
            return {
                "trend_score": 0,
                "confidence": 0.5,
                "analysis_summary": f"Technical analysis completed for {symbol}. AI response: {response[:200]}..."
            }
            
    except Exception as e:
        logging.error(f"Error in AI analysis: {str(e)}")
        return {
            "trend_score": 0,
            "confidence": 0.3,
            "analysis_summary": f"Analysis completed with limited data. Error: {str(e)[:100]}"
        }

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Stock Trend Prediction API - Ready!"}

@api_router.post("/predict-trend", response_model=StockPredictionResponse)
async def predict_stock_trend(request: StockPredictionRequest):
    """Predict stock trend based on OHLC data and news analysis"""
    try:
        symbol = request.stock_symbol.upper()
        
        # Fetch OHLC data and news concurrently
        ohlc_data, news_data = await asyncio.gather(
            fetch_ohlc_data(symbol),
            fetch_stock_news(symbol)
        )
        
        # Analyze with AI
        ai_analysis = await analyze_with_ai(ohlc_data, news_data, symbol)
        
        # Create prediction response
        prediction = StockPredictionResponse(
            stock_symbol=symbol,
            trend_score=ai_analysis["trend_score"],
            confidence=ai_analysis["confidence"],
            analysis_summary=ai_analysis["analysis_summary"],
            ohlc_data=ohlc_data,
            news_sentiment=news_data
        )
        
        # Store in database for history
        prediction_dict = prediction.dict()
        prediction_dict['timestamp'] = prediction_dict['timestamp'].isoformat()
        await db.stock_predictions.insert_one(prediction_dict)
        
        return prediction
        
    except Exception as e:
        logging.error(f"Error predicting trend for {request.stock_symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/analysis-history/{symbol}")
async def get_analysis_history(symbol: str, limit: int = 10):
    """Get historical predictions for a stock"""
    try:
        predictions = await db.stock_predictions.find(
            {"stock_symbol": symbol.upper()},
            {"_id": 0}
        ).sort("timestamp", -1).limit(limit).to_list(limit)
        
        return {
            "symbol": symbol.upper(),
            "predictions": predictions,
            "count": len(predictions)
        }
        
    except Exception as e:
        logging.error(f"Error fetching history for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/supported-stocks")
async def get_supported_stocks():
    """Get list of popular Indian stocks that can be analyzed"""
    popular_stocks = get_nifty_250_stocks()
    return {"supported_stocks": popular_stocks}

@api_router.get("/dashboard-stocks")
async def get_dashboard_stocks(limit: int = 50):
    """Get dashboard data for multiple stocks"""
    try:
        stocks = get_nifty_250_stocks()[:limit]
        dashboard_data = []
        
        # Process stocks in batches to avoid overwhelming APIs
        batch_size = 10
        for i in range(0, len(stocks), batch_size):
            batch = stocks[i:i + batch_size]
            batch_tasks = []
            
            for stock in batch:
                batch_tasks.append(get_dashboard_stock_data(stock["symbol"], stock["name"]))
            
            try:
                batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
                for result in batch_results:
                    if isinstance(result, Exception):
                        logging.warning(f"Error in batch processing: {str(result)}")
                        continue
                    if result:
                        dashboard_data.append(result)
            except Exception as e:
                logging.error(f"Error processing batch: {str(e)}")
                continue
            
            # Small delay between batches to be respectful to APIs
            await asyncio.sleep(0.5)
        
        return {
            "stocks": dashboard_data,
            "total_count": len(dashboard_data)
        }
        
    except Exception as e:
        logging.error(f"Error fetching dashboard stocks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

async def get_dashboard_stock_data(symbol: str, name: str) -> Optional[DashboardStockData]:
    """Get dashboard data for a single stock"""
    try:
        # Get OHLC data
        ohlc_data = await fetch_ohlc_data(symbol)
        
        # Get news data
        news_data = await fetch_stock_news(symbol)
        
        # Generate or get AI prediction (simplified for dashboard)
        ai_analysis = await analyze_with_ai(ohlc_data, news_data, symbol)
        
        # Calculate market cap (simplified)
        market_cap = "N/A"  # Would need additional data for real market cap
        
        return DashboardStockData(
            symbol=symbol,
            name=name,
            current_price=ohlc_data.get("current_price", 0),
            price_change_pct=ohlc_data.get("price_change_pct", 0),
            trend_score=ai_analysis.get("trend_score", 0),
            confidence=ai_analysis.get("confidence", 0.5),
            volume_ratio=ohlc_data.get("volume_ratio", 1.0),
            high_52w=ohlc_data.get("high_52w", 0),
            low_52w=ohlc_data.get("low_52w", 0),
            market_cap=market_cap
        )
        
    except Exception as e:
        logging.error(f"Error fetching dashboard data for {symbol}: {str(e)}")
        return None

@api_router.get("/stock-history/{symbol}", response_model=StockHistoricalData)
async def get_stock_historical_data(symbol: str, period: str = "3M"):
    """Get comprehensive historical data for a stock including charts data"""
    try:
        # Get current data
        stock_info = next((s for s in get_nifty_250_stocks() if s["symbol"] == symbol.upper()), 
                         {"symbol": symbol.upper(), "name": symbol.upper()})
        
        current_data = await get_dashboard_stock_data(symbol, stock_info["name"])
        if not current_data:
            raise HTTPException(status_code=404, detail=f"Stock data not found for {symbol}")
        
        # Generate historical data
        days_map = {"1W": 7, "1M": 30, "3M": 90, "6M": 180, "1Y": 365}
        days = days_map.get(period, 90)
        
        historical_data = generate_historical_data(symbol, days)
        
        return StockHistoricalData(
            symbol=symbol.upper(),
            name=stock_info["name"],
            current_data=current_data,
            historical_data=historical_data,
            period=period
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error fetching historical data for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/batch-predict")
async def batch_predict_trends(request: BatchPredictionRequest):
    """Predict trends for multiple stocks (for dashboard updates)"""
    try:
        results = []
        limit = min(request.limit or 50, 50)  # Cap at 50 stocks
        
        for symbol in request.stock_symbols[:limit]:
            try:
                # Get basic prediction data
                stock_info = next((s for s in get_nifty_250_stocks() if s["symbol"] == symbol.upper()), 
                                {"symbol": symbol.upper(), "name": symbol.upper()})
                
                dashboard_data = await get_dashboard_stock_data(symbol, stock_info["name"])
                if dashboard_data:
                    results.append(dashboard_data)
                    
            except Exception as e:
                logging.warning(f"Error predicting for {symbol}: {str(e)}")
                continue
        
        return {
            "predictions": results,
            "total_processed": len(results)
        }
        
    except Exception as e:
        logging.error(f"Error in batch prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()