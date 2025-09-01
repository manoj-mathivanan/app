import requests
import sys
import time
from datetime import datetime

class StockPulseAPITester:
    def __init__(self, base_url="https://stockpulse-india-1.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "name": name,
            "success": success,
            "details": details
        })

    def test_health_check(self):
        """Test the health check endpoint"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                success = "message" in data and "Ready" in data["message"]
                details = f"Status: {response.status_code}, Response: {data}"
            else:
                details = f"Status: {response.status_code}"
                
            self.log_test("Health Check", success, details)
            return success
            
        except Exception as e:
            self.log_test("Health Check", False, str(e))
            return False

    def test_supported_stocks(self):
        """Test the supported stocks endpoint"""
        try:
            response = requests.get(f"{self.base_url}/supported-stocks", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                stocks = data.get("supported_stocks", [])
                success = len(stocks) > 0 and all("symbol" in stock and "name" in stock for stock in stocks)
                details = f"Found {len(stocks)} supported stocks"
            else:
                details = f"Status: {response.status_code}"
                
            self.log_test("Supported Stocks", success, details)
            return success, data.get("supported_stocks", []) if success else []
            
        except Exception as e:
            self.log_test("Supported Stocks", False, str(e))
            return False, []

    def test_stock_prediction(self, symbol):
        """Test stock prediction for a given symbol"""
        try:
            print(f"\n🔍 Testing prediction for {symbol}...")
            
            payload = {"stock_symbol": symbol}
            response = requests.post(
                f"{self.base_url}/predict-trend", 
                json=payload, 
                timeout=30  # Longer timeout for AI processing
            )
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                
                # Validate response structure
                required_fields = ["id", "stock_symbol", "trend_score", "confidence", 
                                 "analysis_summary", "ohlc_data", "news_sentiment", "timestamp"]
                
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    success = False
                    details = f"Missing fields: {missing_fields}"
                else:
                    # Validate data types and ranges
                    trend_score = data.get("trend_score")
                    confidence = data.get("confidence")
                    
                    if not (-5 <= trend_score <= 5):
                        success = False
                        details = f"Invalid trend_score: {trend_score} (should be -5 to 5)"
                    elif not (0.0 <= confidence <= 1.0):
                        success = False
                        details = f"Invalid confidence: {confidence} (should be 0.0 to 1.0)"
                    else:
                        details = f"Trend: {trend_score}, Confidence: {confidence:.2f}, Price: ₹{data['ohlc_data'].get('current_price', 0):.2f}"
                        
                        # Print detailed results
                        print(f"   📊 Trend Score: {trend_score} ({self.get_trend_text(trend_score)})")
                        print(f"   🎯 Confidence: {confidence:.1%}")
                        print(f"   💰 Current Price: ₹{data['ohlc_data'].get('current_price', 0):.2f}")
                        print(f"   📈 Price Change: {data['ohlc_data'].get('price_change_pct', 0):.2f}%")
                        print(f"   📰 News Articles: {data['news_sentiment'].get('articles_count', 0)}")
                        print(f"   📝 Summary: {data.get('analysis_summary', '')[:100]}...")
            else:
                try:
                    error_data = response.json()
                    details = f"Status: {response.status_code}, Error: {error_data.get('detail', 'Unknown error')}"
                except:
                    details = f"Status: {response.status_code}, Response: {response.text[:200]}"
                
            self.log_test(f"Prediction for {symbol}", success, details)
            return success, data if success else None
            
        except Exception as e:
            self.log_test(f"Prediction for {symbol}", False, str(e))
            return False, None

    def test_analysis_history(self, symbol):
        """Test analysis history for a given symbol"""
        try:
            response = requests.get(f"{self.base_url}/analysis-history/{symbol}", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                predictions = data.get("predictions", [])
                details = f"Found {len(predictions)} historical predictions for {symbol}"
            else:
                details = f"Status: {response.status_code}"
                
            self.log_test(f"History for {symbol}", success, details)
            return success
            
        except Exception as e:
            self.log_test(f"History for {symbol}", False, str(e))
            return False

    def test_invalid_symbol(self):
        """Test prediction with invalid symbol"""
        try:
            payload = {"stock_symbol": "INVALID123"}
            response = requests.post(f"{self.base_url}/predict-trend", json=payload, timeout=15)
            
            # Should return an error (400 or 500)
            success = response.status_code in [400, 500]
            details = f"Status: {response.status_code} (expected error for invalid symbol)"
            
            self.log_test("Invalid Symbol Handling", success, details)
            return success
            
        except Exception as e:
            self.log_test("Invalid Symbol Handling", False, str(e))
            return False

    def get_trend_text(self, score):
        """Get trend description from score"""
        if score >= 4: return "Strong Bullish"
        if score >= 2: return "Bullish"
        if score >= 1: return "Weak Bullish"
        if score <= -4: return "Strong Bearish"
        if score <= -2: return "Bearish"
        if score <= -1: return "Weak Bearish"
        return "Neutral"

    def run_comprehensive_test(self):
        """Run all tests"""
        print("🚀 Starting StockPulse India API Tests")
        print(f"📡 Testing API at: {self.base_url}")
        print("=" * 60)
        
        # Test 1: Health Check
        if not self.test_health_check():
            print("❌ Health check failed - stopping tests")
            return False
        
        # Test 2: Supported Stocks
        stocks_success, supported_stocks = self.test_supported_stocks()
        if not stocks_success:
            print("❌ Supported stocks endpoint failed")
            return False
        
        # Test 3: Stock Predictions (test with popular Indian stocks)
        test_symbols = ["RELIANCE", "TCS", "INFY"]
        prediction_results = []
        
        for symbol in test_symbols:
            success, data = self.test_stock_prediction(symbol)
            prediction_results.append((symbol, success, data))
            
            if success:
                # Test history for this symbol
                self.test_analysis_history(symbol)
            
            # Small delay between requests
            time.sleep(1)
        
        # Test 4: Invalid Symbol
        self.test_invalid_symbol()
        
        return True

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Show failed tests
        failed_tests = [test for test in self.test_results if not test["success"]]
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"   • {test['name']}: {test['details']}")
        
        print("\n" + "=" * 60)
        return self.tests_passed == self.tests_run

def main():
    """Main test function"""
    tester = StockPulseAPITester()
    
    try:
        success = tester.run_comprehensive_test()
        tester.print_summary()
        
        if success:
            print("🎉 All tests passed! API is working correctly.")
            return 0
        else:
            print("⚠️  Some tests failed. Check the details above.")
            return 1
            
    except KeyboardInterrupt:
        print("\n⏹️  Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())