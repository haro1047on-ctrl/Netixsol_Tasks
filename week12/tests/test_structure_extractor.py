"""
Tests for Legal Structure Extraction into Pydantic Schemas.
"""

from pathlib import Path
import pytest

from week12.src.config import STATUTES_DIR, JUDGMENTS_DIR, CONTRACTS_DIR
from week12.src.extractor.statute_extractor import StatuteExtractor
from week12.src.extractor.judgment_extractor import JudgmentExtractor
from week12.src.extractor.contract_extractor import ContractExtractor


def test_statute_structure_extraction():
    extractor = StatuteExtractor()
    sample_file = next(STATUTES_DIR.glob("*.json"))
    res = extractor.process_file_and_save(sample_file, STATUTES_DIR.parent.parent / "processed" / "test_statute.json")

    assert res["act_name"]
    assert res["year"] > 1800
    assert len(res["sections"]) > 0
    assert "section_number" in res["sections"][0]
    assert "title" in res["sections"][0]


def test_judgment_structure_extraction():
    extractor = JudgmentExtractor()
    sample_file = next(JUDGMENTS_DIR.glob("*.json"))
    res = extractor.process_file_and_save(sample_file, JUDGMENTS_DIR.parent.parent / "processed" / "test_judgment.json")

    assert res["court"]
    assert res["citation"]
    assert res["parties"]["petitioner"]
    assert res["parties"]["respondent"]
    assert len(res["issues"]) > 0
    assert res["holding"]


def test_contract_structure_extraction():
    extractor = ContractExtractor()
    sample_file = next(CONTRACTS_DIR.glob("*.json"))
    res = extractor.process_file_and_save(sample_file, CONTRACTS_DIR.parent.parent / "processed" / "test_contract.json")

    assert res["title"]
    assert res["contract_type"]
    assert res["governing_law"]
    assert len(res["clauses"]) > 0
    assert "clause_number" in res["clauses"][0]
