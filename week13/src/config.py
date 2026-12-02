"""
Configuration and shared paths for Week 13 Capstone:
Ilm Academy — AI Tutor & Adaptive Learning Platform.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CONTENT_DIR = DATA_DIR / "content"
INDICES_DIR = DATA_DIR / "indices"
CHROMA_DB_DIR = INDICES_DIR / "chroma_db"
LEARNER_DATA_DIR = DATA_DIR / "learner_data"
MODELS_DIR = DATA_DIR / "models"

RESULTS_DIR = PROJECT_ROOT / "results"
EDA_DIR = RESULTS_DIR / "eda"
DOCS_DIR = PROJECT_ROOT / "docs"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
TESTS_DIR = PROJECT_ROOT / "tests"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"

for p in [
    CONTENT_DIR,
    CHROMA_DB_DIR,
    LEARNER_DATA_DIR,
    MODELS_DIR,
    RESULTS_DIR,
    EDA_DIR,
    DOCS_DIR,
    NOTEBOOKS_DIR,
    SCRIPTS_DIR,
]:
    p.mkdir(parents=True, exist_ok=True)

PLATFORM_NAME = "Ilm Academy AI Tutor & Adaptive Learning Platform"
TOTAL_STUDENTS_CLIENT = 8000
BASELINE_DROPOUT_RATE = 0.45
RANDOM_SEED = 42
ZPD_LOW = 0.60
ZPD_HIGH = 0.80
MASTERY_THRESHOLD = 0.70
