"""
Tests for PDF Classifier and Text/Table Extractor.
"""

from pathlib import Path
import pytest
import fitz

from week12.src.config import STATUTES_DIR, SCANNED_URDU_DIR
from week12.src.parser.pdf_classifier import PDFClassifier
from week12.src.parser.text_extractor import LegalDocumentExtractor


def test_digital_vs_scanned_pdf_classifier():
    classifier = PDFClassifier()

    # Test digital PDF from statutes
    digital_pdfs = list(STATUTES_DIR.glob("*.pdf"))
    assert len(digital_pdfs) > 0, "Expected at least one digital statute PDF"
    dig_res = classifier.classify_document(digital_pdfs[0])
    assert dig_res["document_classification"] == "DIGITAL_NATIVE"
    assert dig_res["breakdown"]["digital_pages"] > 0

    # Test scanned image PDF from scanned_urdu
    scanned_pdfs = list(SCANNED_URDU_DIR.glob("*.pdf"))
    assert len(scanned_pdfs) > 0, "Expected at least one scanned PDF"
    scan_res = classifier.classify_document(scanned_pdfs[0])
    assert scan_res["document_classification"] == "SCANNED_IMAGE"
    assert scan_res["breakdown"]["scanned_pages"] > 0


def test_text_and_table_extractor():
    extractor = LegalDocumentExtractor()
    digital_pdfs = list(STATUTES_DIR.glob("*.pdf"))
    doc_res = extractor.extract_from_pdf(digital_pdfs[0])

    assert "full_text" in doc_res
    assert len(doc_res["full_text"]) > 100
    assert doc_res["total_pages"] >= 1
    assert "pages" in doc_res
    assert len(doc_res["pages"][0]["blocks"]) > 0
