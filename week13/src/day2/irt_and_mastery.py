"""
Day 2 — Task 2: Student Concept Mastery & 1PL / 2PL IRT Calibration.
Estimates per-student concept mastery, fits 1PL (Rasch) and 2PL Item Response Theory models,
and detects bad/weak questions (low discrimination or extreme difficulty).
"""

import json
import math
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
from scipy.optimize import minimize

from week13.src.config import LEARNER_DATA_DIR, DATA_DIR, RESULTS_DIR


def sigmoid(x: np.ndarray | float) -> np.ndarray | float:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -15.0, 15.0)))


def compute_student_concept_mastery(df_inter: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """
    Computes recency-weighted mastery score [0, 1] per (student_id, concept_id).
    """
    mastery: Dict[str, Dict[str, float]] = {}
    df_s = df_inter.sort_values(["student_id", "attempt_idx"])
    for (sid, cid), grp in df_s.groupby(["student_id", "concept_id"]):
        # Exponentially weighted moving average + BKT-style prior
        p_m = 0.35
        for c in grp["correct"].values:
            if c == 1:
                p_m = p_m + 0.30 * (1.0 - p_m)
            else:
                p_m = p_m * 0.72
        mastery.setdefault(sid, {})[cid] = round(float(np.clip(p_m, 0.02, 0.99)), 4)

    with open(LEARNER_DATA_DIR / "student_mastery.json", "w", encoding="utf-8") as f:
        json.dump(mastery, f)
    return mastery


def fit_irt_1pl_and_2pl(df_inter: pd.DataFrame) -> Dict[str, Any]:
    """
    Fits 1PL (Rasch) and 2PL IRT via joint regularized maximum likelihood:
    - 1PL: P(X_ij = 1) = sigmoid(theta_i - b_j)
    - 2PL: P(X_ij = 1) = sigmoid(a_j * (theta_i - b_j))
    Flags weak/bad questions where estimated discrimination a_j < 0.25 or |b_j| > 3.0.
    """
    students = sorted(df_inter["student_id"].unique())
    questions = sorted(df_inter["question_id"].unique())
    s_idx_map = {s: i for i, s in enumerate(students)}
    q_idx_map = {q: i for i, q in enumerate(questions)}

    s_ids = df_inter["student_id"].map(s_idx_map).values
    q_ids = df_inter["question_id"].map(q_idx_map).values
    y = df_inter["correct"].values.astype(float)

    n_s = len(students)
    n_q = len(questions)

    # 1. Fit 1PL (Rasch) via fast alternating gradient steps
    theta_1pl = np.zeros(n_s)
    b_1pl = np.zeros(n_q)
    lr = 0.08
    for _ in range(35):
        logits = theta_1pl[s_ids] - b_1pl[q_ids]
        p = sigmoid(logits)
        err = y - p
        grad_t = np.bincount(s_ids, weights=err, minlength=n_s) - 0.05 * theta_1pl
        grad_b = np.bincount(q_ids, weights=-err, minlength=n_q) - 0.05 * b_1pl
        theta_1pl += lr * grad_t / np.maximum(1, np.bincount(s_ids, minlength=n_s))
        b_1pl += lr * grad_b / np.maximum(1, np.bincount(q_ids, minlength=n_q))
        theta_1pl -= theta_1pl.mean()

    # 2. Fit 2PL (a_j, b_j, theta_i)
    theta_2pl = theta_1pl.copy()
    b_2pl = b_1pl.copy()
    a_2pl = np.ones(n_q)

    # Estimate item discrimination & difficulty given student ability estimates
    for _ in range(3):
        # Update items
        for j in range(n_q):
            mask = q_ids == j
            if mask.sum() < 10:
                continue
            th_j = theta_2pl[s_ids[mask]]
            y_j = y[mask]
            # Point-biserial correlation sanity check + logistic fit
            corr = np.corrcoef(th_j, y_j)[0, 1] if np.std(y_j) > 0 and np.std(th_j) > 0 else 0.0
            a_est = float(np.clip(corr * 2.8, -0.5, 2.5))
            # Solve difficulty b_j from item mean accuracy
            p_mean = float(np.clip(y_j.mean(), 0.03, 0.97))
            b_est = float(np.clip(-math.log(p_mean / (1.0 - p_mean)) / max(0.3, abs(a_est)), -3.5, 3.5))
            a_2pl[j] = round(a_est, 3)
            b_2pl[j] = round(b_est, 3)

        # Update theta
        logits = a_2pl[q_ids] * (theta_2pl[s_ids] - b_2pl[q_ids])
        p = sigmoid(logits)
        err = (y - p) * a_2pl[q_ids]
        grad_t = np.bincount(s_ids, weights=err, minlength=n_s) - 0.08 * theta_2pl
        theta_2pl += 0.1 * grad_t / np.maximum(1, np.bincount(s_ids, minlength=n_s))
        theta_2pl -= theta_2pl.mean()

    with open(DATA_DIR / "question_bank.json", "r", encoding="utf-8") as f:
        q_bank = {q["question_id"]: q for q in json.load(f)}

    irt_items: List[Dict[str, Any]] = []
    bad_questions: List[Dict[str, Any]] = []

    for j, qid in enumerate(questions):
        a_val = float(a_2pl[j])
        b_val = float(b_2pl[j])
        q_meta = q_bank.get(qid, {})
        reason = None
        if a_val < 0.25:
            reason = f"Low/negative discrimination (a={a_val:.2f} < 0.25) — fails to separate strong vs weak learners"
        elif abs(b_val) > 3.0:
            reason = f"Extreme difficulty (b={b_val:.2f}) — provides negligible information in ZPD"

        entry = {
            "question_id": qid,
            "concept_id": q_meta.get("concept_id", ""),
            "tagged_difficulty": q_meta.get("difficulty", 3),
            "irt_1pl_b": round(float(b_1pl[j]), 3),
            "irt_2pl_a": round(a_val, 3),
            "irt_2pl_b": round(b_val, 3),
            "is_bad_question": reason is not None,
            "flag_reason": reason,
        }
        irt_items.append(entry)
        if reason:
            bad_questions.append(entry)

    payload = {
        "total_items_calibrated": len(irt_items),
        "bad_questions_count": len(bad_questions),
        "bad_questions": bad_questions,
        "items": irt_items,
    }
    with open(RESULTS_DIR / "day2_irt_calibration.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return payload
