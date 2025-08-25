import re
from typing import List, Tuple, Dict
from statistics import mean
from models.data_models import (
    Tweet, SentimentAnalysis, FinancialTicker, SentimentType, FinancialDirection
)
from config.logging_config import setup_logger

logger = setup_logger(__name__, "sentiment_analysis.log")

POSITIVE_WORDS = {
    "great","good","amazing","love","bullish","buy","surge","win","growth","up","pump",
    "rocket","moon","beat","record","innovative","strong","profit","rally","optimistic"
}
NEGATIVE_WORDS = {
    "bad","terrible","hate","bearish","sell","crash","down","dump","loss","miss","risk",
    "weak","problem","issue","fear","concern","decline","drop","recession","lawsuit"
}
BULLISH_CUES = {"buy","bull","bullish","long","call","calls","call options","rally","accumulate","moon","pump","up"}
BEARISH_CUES = {"sell","bear","bearish","short","puts","put","put options","dump","down","trim"}

TICKER_PATTERN = re.compile(r"\$[A-Z]{1,5}\b|(?<![A-Za-z])([A-Z]{2,5})(?:\s|$)")

def _score_text(text: str) -> float:
    t = text.lower()
    pos = sum(w in t for w in POSITIVE_WORDS)
    neg = sum(w in t for w in NEGATIVE_WORDS)
    if pos == 0 and neg == 0:
        return 0.0
    score = (pos - neg) / (pos + neg)
    return max(-1.0, min(1.0, score))

def _label_from_score(score: float) -> SentimentType:
    if score > 0.15:
        return SentimentType.POSITIVE
    if score < -0.15:
        return SentimentType.NEGATIVE
    return SentimentType.NEUTRAL

def _direction_from_text(text: str) -> FinancialDirection:
    tl = text.lower()
    bull = any(k in tl for k in BULLISH_CUES)
    bear = any(k in tl for k in BEARISH_CUES)
    if bull and not bear:
        return FinancialDirection.BULLISH
    if bear and not bull:
        return FinancialDirection.BEARISH
    if bull and bear:
        return FinancialDirection.NEUTRAL
    return FinancialDirection.UNKNOWN

def extract_tickers(text: str) -> List[str]:
    syms = set()
    for m in TICKER_PATTERN.findall(text):
        if isinstance(m, tuple):
            m = m[0]
        if not m:
            continue
        sym = m[1:] if m.startswith("$") else m
        if 1 <= len(sym) <= 5:
            syms.add(sym.upper())
    return list(syms)

class SentimentAnalyzer:
    """
    Simple, fast rule-based sentiment and ticker extractor.
    Replace with an LLM or ML model later if desired.
    """

    def analyze_tweets_sentiment(self, tweets: List[Tweet]) -> Tuple[List[Dict], SentimentAnalysis]:
        per_tweet = []
        scores = []

        for tw in tweets:
            s = _score_text(tw.text)
            label = _label_from_score(s)
            per_tweet.append({
                "tweet_id": tw.id,
                "text": tw.text,
                "created_at": tw.created_at,
                "sentiment": label.value,
                "score": round(s, 3),
            })
            scores.append(s)

        overall = mean(scores) if scores else 0.0
        overall_label = _label_from_score(overall)

        agg = SentimentAnalysis(
            overall_sentiment=overall_label,
            sentiment_score=round(overall, 3),
            confidence=min(1.0, max(0.3, len(tweets)/50.0)),  # naive confidence
            key_themes=[],
            emotional_indicators={"avg_score": round(overall, 3)}
        )
        logger.info(f"Aggregate sentiment: {agg.overall_sentiment} ({agg.sentiment_score})")
        return per_tweet, agg

    def extract_financial_tickers(self, tweets: List[Tweet]) -> List[FinancialTicker]:
        tickers: Dict[str, List[FinancialDirection]] = {}
        contexts: Dict[str, str] = {}

        for tw in tweets:
            syms = extract_tickers(tw.text)
            if not syms:
                continue
            direction = _direction_from_text(tw.text)
            for sym in syms:
                tickers.setdefault(sym, []).append(direction)
                # keep a short context example
                if sym not in contexts:
                    contexts[sym] = tw.text[:220]

        results: List[FinancialTicker] = []
        for sym, dirs in tickers.items():
            # simple majority vote ignoring UNKNOWN
            votes = [d for d in dirs if d != FinancialDirection.UNKNOWN]
            if votes:
                bull = votes.count(FinancialDirection.BULLISH)
                bear = votes.count(FinancialDirection.BEARISH)
                if bull > bear:
                    dir_ = FinancialDirection.BULLISH
                    conf = bull / len(votes)
                elif bear > bull:
                    dir_ = FinancialDirection.BEARISH
                    conf = bear / len(votes)
                else:
                    dir_ = FinancialDirection.NEUTRAL
                    conf = 0.5
            else:
                dir_ = FinancialDirection.UNKNOWN
                conf = 0.3

            results.append(FinancialTicker(
                symbol=sym,
                direction=dir_,
                confidence=round(conf, 2),
                context=contexts.get(sym)
            ))

        return results
