from models.data_models import StructuredReport
from tools.pdf_generator import generate_pdf_report
from config.logging_config import setup_logger

logger = setup_logger(__name__, "pdf_report_agent.log")

class PDFReportAgent:
    def generate(self, structured: StructuredReport, output_path: str = "output/report.pdf") -> str:
        generate_pdf_report(structured, output_file=output_path)
        logger.info(f"Report generated at {output_path}")
        return output_path
