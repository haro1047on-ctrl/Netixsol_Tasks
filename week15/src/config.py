"""
Configuration and shared constants for Week 15 Capstone:
RaftarExpress — AI Last-Mile Logistics Platform (Lahore).
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
MODELS_DIR = DATA_DIR / "models"
RESULTS_DIR = PROJECT_ROOT / "results"
EDA_DIR = RESULTS_DIR / "eda"
DOCS_DIR = PROJECT_ROOT / "docs"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
TESTS_DIR = PROJECT_ROOT / "tests"
DOCKER_DIR = PROJECT_ROOT / "docker"

for p in [RAW_DIR, PROCESSED_DIR, MODELS_DIR, RESULTS_DIR, EDA_DIR, DOCS_DIR, NOTEBOOKS_DIR, DOCKER_DIR]:
    p.mkdir(parents=True, exist_ok=True)

CLIENT_NAME = "RaftarExpress"
CITY = "Lahore, Pakistan"
LAHORE_CENTER = (31.5204, 74.3587)
H3_RESOLUTION = 8  # ~0.737 km^2 avg hex area, ~461m edge length -> ideal urban last-mile dispatch zone
RANDOM_SEED = 42
DUCKDB_GIS_PATH = PROCESSED_DIR / "raftarexpress_gis.duckdb"
