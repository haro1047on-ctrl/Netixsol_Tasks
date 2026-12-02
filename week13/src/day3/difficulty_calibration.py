"""
Day 3 — Task 5: Difficulty Calibration (LLM/Predicted vs Measured IRT Difficulty) & Weak Question Retirement.
"""

import json
import numpy as np
from scipy.stats import pearsonr, spearmanr
from typing import Dict, Any

from week13.src.config import DATA_DIR, RESULTS_DIR


def calibrate_and_retire_questions() -> Dict[str, Any]:
    with open(RESULTS_DIR / "day2_irt_calibration.json", "r", encoding="utf-8") as f:
        irt_data = json.load(f)
    with open(DATA_DIR / "question_bank.json", "r", encoding="utf-8") as f:
        q_bank = json.load(f)

    irt_map = {item["question_id"]: item for item in irt_data["items"]}

    pred_diffs = []
    meas_diffs = []
    retired_questions = []
    calibrated_questions = []

    for q in q_bank:
        qid = q["question_id"]
        irt = irt_map.get(qid)
        if not irt:
            continue

        # Map tagged/LLM difficulty (1..5) to IRT scale [-1.5, +1.5]
        pred_b = (q["difficulty"] - 3.0) * 0.75
        meas_b = irt["irt_2pl_b"]
        a_val = irt["irt_2pl_a"]

        pred_diffs.append(pred_b)
        meas_diffs.append(meas_b)

        # Calibrated discrete difficulty 1..5 from measured IRT b
        calibrated_level = int(np.clip(round(meas_b / 0.75 + 3.0), 1, 5))
        discrepancy = abs(pred_b - meas_b)

        should_retire = bool(irt["is_bad_question"] or a_val < 0.25 or discrepancy > 2.2)
        if should_retire:
            retired_questions.append({
                "question_id": qid,
                "concept_id": q["concept_id"],
                "irt_2pl_a": a_val,
                "irt_2pl_b": meas_b,
                "predicted_b": round(pred_b, 3),
                "reason": irt.get("flag_reason") or f"Severe difficulty miscalibration (|delta b|={discrepancy:.2f})",
            })

        q_copy = dict(q)
        q_copy["irt_2pl_a"] = a_val
        q_copy["irt_2pl_b"] = meas_b
        q_copy["calibrated_difficulty"] = calibrated_level
        q_copy["status"] = "RETIRED" if should_retire else "ACTIVE"
        calibrated_questions.append(q_copy)

    r_pearson, _ = pearsonr(pred_diffs, meas_diffs)
    r_spearman, _ = spearmanr(pred_diffs, meas_diffs)
    mae = float(np.mean(np.abs(np.array(pred_diffs) - np.array(meas_diffs))))

    with open(DATA_DIR / "question_bank_calibrated.json", "w", encoding="utf-8") as f:
        json.dump(calibrated_questions, f, indent=2)

    report = {
        "total_questions_checked": len(calibrated_questions),
        "active_questions": len(calibrated_questions) - len(retired_questions),
        "retired_questions_count": len(retired_questions),
        "pearson_r_pred_vs_irt": round(float(r_pearson), 4),
        "spearman_rho_pred_vs_irt": round(float(r_spearman), 4),
        "mae_difficulty_scale": round(mae, 4),
        "retired_sample": retired_questions[:10],
    }
    with open(RESULTS_DIR / "day3_difficulty_calibration.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
