import os
from agents.x_data_collector_agent import XDataCollectorAgent
from agents.sentiment_analyzer_agent import SentimentAnalyzerAgent
from agents.output_structurer_agent import arrange_output
from agents.pdf_report_agent import PDFReportAgent
from config.logging_config import setup_logger
from dotenv import load_dotenv

load_dotenv()
BEARER_TOKEN = os.getenv("X_BEARER_TOKEN")

logger = setup_logger(__name__, "main.log")

# ---- CONFIG ----
USERNAMES = [
    "FastAPI"
]
TWEETS_PER_CREATOR = 3
OUTPUT_PDF = "output/report.pdf"
# ---------------

def main():
    if not BEARER_TOKEN:
        raise SystemExit("Environment variable X_BEARER_TOKEN is missing. Please set it with your Bearer token.")

    logger.info("=== CrowdWisdomTradingAI run started ===")
    collector = XDataCollectorAgent(BEARER_TOKEN)
    analyzer_agent = SentimentAnalyzerAgent()
    pdf_agent = PDFReportAgent()

    logger.info(f"Collecting tweets for {len(USERNAMES)} users...")
    creators_data = collector.collect_user_tweets(USERNAMES, max_results=TWEETS_PER_CREATOR)
    logger.info("Collection complete.")

    logger.info("Analyzing sentiment...")
    analyzed = analyzer_agent.analyze(creators_data)
    logger.info("Analysis complete.")

    logger.info("Structuring output...")
    structured = arrange_output(analyzed)

    logger.info("Generating PDF report...")
    pdf_path = pdf_agent.generate(structured, OUTPUT_PDF)
    logger.info(f"PDF generated: {pdf_path}")

    logger.info("=== Finished successfully ===")
    print(f"✅ Done. PDF report at: {pdf_path}")

if __name__ == "__main__":
    main()