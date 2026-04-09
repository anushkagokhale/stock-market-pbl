import yfinance as yf
import requests
import os
from datetime import datetime
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Initialize VADER once
analyzer = SentimentIntensityAnalyzer()

def get_current_price(ticker: str) -> float:
    """Get real-time stock price"""
    try:
        stock = yf.Ticker(ticker.upper())
        price = stock.fast_info.get("lastPrice")
        if price is None:
            price = stock.info.get("regularMarketPrice") or stock.info.get("currentPrice")
        return float(price) if price else 0.0
    except Exception as e:
        print(f"⚠️ Price error for {ticker}: {e}")
        return 0.0

def fetch_news_headlines(ticker: str, num_headlines: int = 5) -> list[str]:
    """Fetch news headlines using NewsAPI"""
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        return []
    
    url = f"https://newsapi.org/v2/everything?q={ticker}&language=en&sortBy=publishedAt&pageSize={num_headlines}&apiKey={api_key}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        articles = resp.json().get("articles", [])
        return [a["title"] for a in articles if a.get("title")]
    except Exception as e:
        print(f"⚠️ News error for {ticker}: {e}")
        return []

def get_sentiment_score(headline: str) -> float:
    """Get sentiment score using VADER"""
    return analyzer.polarity_scores(headline)["compound"]

def fetch_processed_data(ticker: str) -> list[dict]:
    """Main function: Get price + news + sentiment"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    price = get_current_price(ticker)
    headlines = fetch_news_headlines(ticker)

    if not headlines:
        headlines = ["No recent news available"]

    records = []
    for headline in headlines:
        sentiment = get_sentiment_score(headline)
        records.append({
            "timestamp": timestamp,
            "ticker": ticker.upper(),
            "price": price,
            "headline": headline,
            "sentiment_score": sentiment
        })
    return records