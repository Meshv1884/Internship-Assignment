from datetime import datetime
from typing import List
from models.data_models import StructuredReport, UserAnalysis
from config.logging_config import setup_logger

logger = setup_logger(__name__, "output_structure_agent.log")

def arrange_output(user_analyses: List[UserAnalysis]) -> StructuredReport:
    report = StructuredReport(
        generated_at=datetime.utcnow(),
        users=user_analyses
    )
    logger.info(f"Structured report for {len(user_analyses)} users")
    return report
