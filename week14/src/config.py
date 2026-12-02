"""
Configuration and shared constants for Week 14 Capstone:
PayRah AI SOC Copilot for Cybersecurity.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
INDICES_DIR = DATA_DIR / "indices"
CHROMA_DB_DIR = INDICES_DIR / "chroma_db"
MODELS_DIR = DATA_DIR / "models"

RESULTS_DIR = PROJECT_ROOT / "results"
EDA_DIR = RESULTS_DIR / "eda"
DOCS_DIR = PROJECT_ROOT / "docs"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
REPORTS_DIR = PROJECT_ROOT / "reports"
MONITORING_DIR = PROJECT_ROOT / "monitoring"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
TESTS_DIR = PROJECT_ROOT / "tests"

for p in [
    RAW_DIR, PROCESSED_DIR, CHROMA_DB_DIR, MODELS_DIR,
    RESULTS_DIR, EDA_DIR, DOCS_DIR, NOTEBOOKS_DIR, REPORTS_DIR, MONITORING_DIR, SCRIPTS_DIR,
]:
    p.mkdir(parents=True, exist_ok=True)

CLIENT_NAME = "PayRah Payments (Pvt) Ltd."
DAILY_LOG_VOLUME = 50_000_000
DAILY_RAW_ALERTS = 2_000
BASELINE_FP_RATE = 0.95
RANDOM_SEED = 42
DUCKDB_SIEM_PATH = PROCESSED_DIR / "payrah_siem.duckdb"
