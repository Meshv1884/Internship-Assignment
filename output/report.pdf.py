# output/report_pdf.py
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from typing import List
from models.data_models import UserAnalysis

class PDFReportGenerator:
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate(self, analyses: List[UserAnalysis], filename: str = "sentiment_report.pdf") -> str:
        file_path = os.path.join(self.output_dir, filename)

        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        # Title
        title_style = ParagraphStyle(
            name="Title",
            parent=styles["Heading1"],
            alignment=1,
            fontSize=18,
            spaceAfter=20
        )
        story.append(Paragraph("X Sentiment Analysis Report", title_style))
        story.append(Spacer(1, 12))

        for analysis in analyses:
            # User header
            story.append(Paragraph(f"@{analysis.user}", styles["Heading2"]))
            story.append(Spacer(1, 6))

            # Aggregate Sentiment
            agg = analysis.aggregate_sentiment
            story.append(Paragraph(
                f"Overall Sentiment: <b>{agg.overall_sentiment.value}</b> "
                f"(score={agg.sentiment_score:.2f}, confidence={agg.confidence:.2f})",
                styles["Normal"]
            ))
            story.append(Spacer(1, 6))

            # Financial Tickers
            if analysis.tickers:
                tickers_text = ", ".join([f"{t.symbol} ({t.direction.value})" for t in analysis.tickers])
            else:
                tickers_text = "None"
            story.append(Paragraph(f"Financial Tickers: {tickers_text}", styles["Normal"]))
            story.append(Spacer(1, 12))

            # Table of per-tweet sentiment
            if analysis.tweet_sentiments:
                table_data = [["Tweet", "Sentiment", "Score", "Confidence"]]
                for ts in analysis.tweet_sentiments:
                    table_data.append([
                        ts.tweet.text[:50] + ("..." if len(ts.tweet.text) > 50 else ""),
                        ts.sentiment.overall_sentiment.value,
                        f"{ts.sentiment.sentiment_score:.2f}",
                        f"{ts.sentiment.confidence:.2f}",
                    ])
                table = Table(table_data, colWidths=[200, 80, 60, 80])
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                ]))
                story.append(table)
                story.append(Spacer(1, 20))

        doc.build(story)
        return file_path
