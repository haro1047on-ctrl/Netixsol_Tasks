"""
Configuration and constants for Week 12 Capstone: Khan & Associates AI Legal Assistant.
"""

from pathlib import Path
import os

# Base paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CORPUS_DIR = DATA_DIR / "corpus"
STATUTES_DIR = CORPUS_DIR / "statutes"
JUDGMENTS_DIR = CORPUS_DIR / "judgments"
CONTRACTS_DIR = CORPUS_DIR / "contracts"
SCANNED_URDU_DIR = CORPUS_DIR / "scanned_urdu"

PROCESSED_DIR = DATA_DIR / "processed"
STRUCTURED_JSON_DIR = PROCESSED_DIR / "structured_json"
CHUNKS_DIR = PROCESSED_DIR / "chunks"

INDICES_DIR = DATA_DIR / "indices"
CHROMA_DB_DIR = INDICES_DIR / "chroma_db"
BM25_INDEX_DIR = INDICES_DIR / "bm25"

RESULTS_DIR = PROJECT_ROOT / "results"
DOCS_DIR = PROJECT_ROOT / "docs"

# Ensure directories exist
for p in [
    STATUTES_DIR,
    JUDGMENTS_DIR,
    CONTRACTS_DIR,
    SCANNED_URDU_DIR,
    STRUCTURED_JSON_DIR / "statutes",
    STRUCTURED_JSON_DIR / "judgments",
    STRUCTURED_JSON_DIR / "contracts",
    CHUNKS_DIR / "fixed_size",
    CHUNKS_DIR / "section_level",
    CHUNKS_DIR / "parent_child",
    CHROMA_DB_DIR,
    BM25_INDEX_DIR,
    RESULTS_DIR,
    DOCS_DIR,
]:
    p.mkdir(parents=True, exist_ok=True)

# Processing settings
DEFAULT_EMBEDDING_MODEL = "all-MiniLM-L6-v2"
DEFAULT_SIMILARITY_METRIC = "cosine"
FIXED_CHUNK_SIZE = 500
FIXED_CHUNK_OVERLAP = 50

# Client details
LAW_FIRM_NAME = "Khan & Associates"
PRIMARY_JURISDICTION = "Pakistan (Federal & Provincial) / International Commercial"
