# tools/x_scraper.py

import requests
import logging
import time
from datetime import datetime, timezone

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class XScraper:
    def __init__(self, bearer_token: str):
        self.bearer_token = bearer_token
        self.base_url = "https://api.twitter.com/2/tweets/search/recent"
        self.max_retries = 5

    def get_tweets(self, username: str, max_results: int = 10):
        """
        Fetch recent tweets for a specific user.
        max_results: int (10-100)
        Returns: list of tweet dicts
        """
        if max_results < 10: max_results = 10
        if max_results > 100: max_results = 100

        query = f"from:{username} -is:retweet"
        headers = {"Authorization": f"Bearer {self.bearer_token}"}
        params = {
            "query": query,
            "max_results": max_results,
            "tweet.fields": "created_at,public_metrics,text"
        }

        retry_count = 0
        while retry_count <= self.max_retries:
            try:
                response = requests.get(self.base_url, headers=headers, params=params)

                if response.status_code == 200:
                    data = response.json()
                    return data.get("data", [])

                elif response.status_code == 401:
                    logger.error(f"Unauthorized: Check your Bearer Token. {response.text}")
                    raise Exception("Unauthorized: Invalid Bearer Token")

                elif response.status_code == 429:
                    reset_header = response.headers.get("x-rate-limit-reset")
                    if reset_header:
                        reset_time = datetime.fromtimestamp(int(reset_header), tz=timezone.utc)
                        current_time = datetime.now(timezone.utc)
                        sleep_duration = (reset_time - current_time).total_seconds()

                        if sleep_duration < 0:
                            sleep_duration = 5
                        else:
                            sleep_duration += 5

                        logger.warning(f"429 Too Many Requests. Waiting {sleep_duration:.2f} seconds.")
                        time.sleep(sleep_duration)
                        continue
                    else:
                        backoff = (2 ** retry_count)
                        logger.warning(f"429 Too Many Requests (no reset header). Waiting {backoff}s.")
                        time.sleep(backoff)
                        retry_count += 1
                else:
                    logger.error(f"Request failed: {response.status_code}, {response.text}")
                    response.raise_for_status()

            except requests.exceptions.RequestException as e:
                logger.error(f"An error occurred: {e}")
                retry_count += 1
                time.sleep(2 ** retry_count)

        logger.error(f"Exceeded max retries for {username}")
        return []