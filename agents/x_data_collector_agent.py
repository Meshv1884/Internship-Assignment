# agents/x_data_collector.py

import os
import json
import time
import logging
from typing import List, Dict
from tools.x_scraper import XScraper
from models.data_models import Tweet
from datetime import datetime

# Setup logger
logger = logging.getLogger(__name__)
logging.basicConfig(
    filename='logs/x_data_collector.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class XDataCollectorAgent:
    def __init__(self, bearer_token: str, sleep_between_users: int = 5):
        """
        :param bearer_token: X API Bearer Token
        :param sleep_between_users: Seconds to wait between fetching each user
        """
        self.scraper = XScraper(bearer_token)
        self.sleep_between_users = sleep_between_users

    def collect_user_tweets(self, usernames: List[str], max_results: int = 50) -> Dict[str, List[Tweet]]:
        results: Dict[str, List[Tweet]] = {}

        for user in usernames:
            try:
                logger.info(f"Fetching {max_results} tweets for user: {user}")
                raw_tweets = self.scraper.get_tweets(user, max_results=max_results)

                tweets: List[Tweet] = []
                for t in raw_tweets:
                    try:
                        tweets.append(Tweet(
                            id=t["id"],
                            text=t["text"],
                            created_at=datetime.fromisoformat(t["created_at"].replace("Z", "+00:00")),
                            author=user,
                            metrics=t.get("public_metrics", {})
                        ))
                    except Exception as parse_err:
                        logger.error(f"Parse error for @{user} tweet: {parse_err}")

                results[user] = tweets

            except Exception as e:
                logger.error(f"Failed fetching @{user}: {e}")
                results[user] = []

            # Wait between users to avoid hitting rate limits
            logger.info(f"Sleeping {self.sleep_between_users}s before next user...")
            time.sleep(self.sleep_between_users)

        return results

    def save_to_json(self, data, filepath="output/tweets_data.json"):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        logger.info(f"Saved data to {filepath}")
