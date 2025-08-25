from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime
from enum import Enum

class SentimentType(str, Enum):
    POSITIVE = "Positive"
    NEGATIVE = "Negative"
    NEUTRAL  = "Neutral"
    MIXED    = "Mixed"

class FinancialDirection(str, Enum):
    BULLISH = "Bullish"
    BEARISH = "Bearish"
    NEUTRAL = "Neutral"
    UNKNOWN = "Unknown"

class Tweet(BaseModel):
    id: str
    text: str
    created_at: datetime
    author: str
    metrics: Dict[str, int] = Field(default_factory=dict)

class FinancialTicker(BaseModel):
    symbol: str
    direction: FinancialDirection = FinancialDirection.UNKNOWN
    confidence: float = 0.0
    context: Optional[str] = None

class SentimentAnalysis(BaseModel):
    overall_sentiment: SentimentType = SentimentType.NEUTRAL
    sentiment_score: float = 0.0               # -1..1
    confidence: float = 0.0                    # 0..1
    key_themes: List[str] = Field(default_factory=list)
    emotional_indicators: Dict[str, float] = Field(default_factory=dict)

class UserAnalysis(BaseModel):
    user: str
    tweets: List[Tweet] = Field(default_factory=list)
    tweet_sentiments: List[Dict] = Field(default_factory=list)  # [{tweet_id, sentiment, score}]
    aggregate_sentiment: SentimentAnalysis
    tickers: List[FinancialTicker] = Field(default_factory=list)

class StructuredReport(BaseModel):
    generated_at: datetime
    users: List[UserAnalysis] = Field(default_factory=list)
