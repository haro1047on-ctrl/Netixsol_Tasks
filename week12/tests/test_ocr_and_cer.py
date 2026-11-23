"""
Tests for Character Error Rate (CER), WER, and OCR Evaluation.
"""

import pytest
from week12.src.ocr.cer_evaluator import OCREvaluator


def test_cer_identical_strings():
    ref = "عدالت عالیہ لاہور حکم امتناعی"
    hyp = "عدالت عالیہ لاہور حکم امتناعی"
    cer = OCREvaluator.compute_cer(ref, hyp)
    assert cer == 0.0, f"Expected 0.0 CER for identical strings, got {cer}"


def test_cer_with_substitutions():
    ref = "مختار نامہ عام"
    hyp = "مختار نامہ خام"  # 1 character replaced
    cer = OCREvaluator.compute_cer(ref, hyp)
    assert 0.0 < cer < 0.2, f"Expected small positive CER, got {cer}"


def test_detailed_evaluation_metrics():
    ref = "Constitution of the Islamic Republic of Pakistan"
    hyp = "Constitushun of the Islamic Republic of Pakiston"
    metrics = OCREvaluator.detailed_evaluation(ref, hyp)

    assert "cer" in metrics
    assert "wer" in metrics
    assert "char_accuracy_pct" in metrics
    assert metrics["char_accuracy_pct"] > 80.0
    assert metrics["error_breakdown"]["substitutions"] > 0
