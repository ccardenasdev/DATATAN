"""Project paths and logging configuration."""

import logging
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
PROCESSED_DIR = DATA_DIR / "processed"
RAW_DATA_PATH = RAW_DIR / "saber11_medellin_2022.csv"
PROCESSED_DATA_PATH = PROCESSED_DIR / "saber11_medellin_2022_processed.parquet"
AUDIT_PATH = PROCESSED_DIR / "audit_report.json"
REPORTS_DIR = PROJECT_ROOT / "reports" / "output"
PROFILING_REPORT_DIR = REPORTS_DIR / "profiling"
ANALYSIS_REPORT_DIR = REPORTS_DIR / "analysis"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
LOGS_DIR = PROJECT_ROOT / "logs"
PIPELINE_VERSION = "0.1.0"


def configure_logging() -> None:
    """Configure console and file logging for command-line runs."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    level_name = os.getenv("DATA_TANK_LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, None)
    if not isinstance(level, int):
        raise ValueError(f"Invalid DATA_TANK_LOG_LEVEL: {level_name}")

    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(LOGS_DIR / "data_tank.log", encoding="utf-8"),
        ],
        force=True,
    )
