import os
from datetime import datetime
from typing import List
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from models.data_models import StructuredReport, UserAnalysis, FinancialTicker
from config.logging_config import setup_logger

logger = setup_logger(__name__, "pdf_generator.log")

def generate_pdf_report(structured: StructuredReport, output_file: str = "output/report.pdf") -> None:
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    doc = SimpleDocTemplate(output_file, pagesize=LETTER)
    styles = getSampleStyleSheet()
    elems: List = []

    title = Paragraph("<b>Sentiment Analysis Report</b>", styles["Title"])
    meta = Paragraph(f"Generated at: {structured.generated_at.strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"])
    elems += [title, Spacer(1, 12), meta, Spacer(1, 18)]

    for user_analysis in structured.users:
        header = Paragraph(f"<b>User: @{user_analysis.user}</b>", styles["Heading2"])
        agg = user_analysis.aggregate_sentiment
        agg_text = Paragraph(
            f"Overall Sentiment: <b>{agg.overall_sentiment.value}</b> "
            f"(score: {agg.sentiment_score}, confidence: {round(agg.confidence,2)})",
            styles["Normal"]
        )
        elems += [header, agg_text, Spacer(1, 8)]

        if user_analysis.tickers:
            data = [["Symbol", "Direction", "Confidence"]]
            for t in user_analysis.tickers:
                data.append([t.symbol, t.direction.value, f"{t.confidence:.2f}"])
            table = Table(data, hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
                ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
                ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                ("ALIGN", (2,1), (2,-1), "RIGHT"),
            ]))
            elems += [Paragraph("<b>Extracted Tickers</b>", styles["Heading3"]), table, Spacer(1, 8)]

        # Recent tweets with sentiment
        tweet_rows = [["Created At", "Sentiment", "Score", "Text"]]
        for t in user_analysis.tweet_sentiments[:10]:  # cap to 10 for PDF brevity
            created = t["created_at"].strftime("%Y-%m-%d %H:%M")
            tweet_rows.append([created, t["sentiment"], f"{t['score']:.2f}", t["text"][:140]])

        ttable = Table(tweet_rows, hAlign="LEFT", colWidths=[90, 70, 50, 330])
        ttable.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
            ("GRID", (0,0), (-1,-1), 0.25, colors.grey),
            ("VALIGN", (0,0), (-1,-1), "TOP"),
        ]))
        elems += [Paragraph("<b>Recent Tweets (sample)</b>", styles["Heading3"]), ttable, Spacer(1, 18)]

    doc.build(elems)
    logger.info(f"PDF generated at {output_file}")
