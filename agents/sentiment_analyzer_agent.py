from typing import Dict, List
from tools.sentiment_analysis import SentimentAnalyzer
from models.data_models import Tweet, UserAnalysis
from config.logging_config import setup_logger

logger = setup_logger(__name__, "sentiment_analyzer_agent.log")

class SentimentAnalyzerAgent:
    def __init__(self):
        self.analyzer = SentimentAnalyzer()

    def analyze(self, data: Dict[str, List[Tweet]]) -> List[UserAnalysis]:
        user_reports: List[UserAnalysis] = []
        for user, tweets in data.items():
            per_tweet, aggregate = self.analyzer.analyze_tweets_sentiment(tweets)
            tickers = self.analyzer.extract_financial_tickers(tweets)
            ua = UserAnalysis(
                user=user,
                tweets=tweets,
                tweet_sentiments=per_tweet,
                aggregate_sentiment=aggregate,
                tickers=tickers
            )
            logger.info(f"Analyzed @{user}: {aggregate.overall_sentiment.value}, tickers={len(tickers)}")
            user_reports.append(ua)
        return user_reports
