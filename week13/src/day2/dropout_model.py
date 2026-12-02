"""
Day 2 — Task 5: Dropout Early-Warning Model (LightGBM + PR-AUC + SHAP Explanations + Risk Actions).
Predicts dropout risk from Weeks 1-3 behavior using a strict student-level split.
"""

import json
from typing import Dict, Any, List
import numpy as np
import pandas as pd
import lightgbm as lgb
import shap
from sklearn.model_selection import train_test_split
from sklearn.metrics import average_precision_score, roc_auc_score, f1_score

from week13.src.config import LEARNER_DATA_DIR, RESULTS_DIR, MODELS_DIR, RANDOM_SEED


FEATURE_COLS = [
    "early_accuracy",
    "week1_2_acc_drop",
    "avg_response_time",
    "hint_rate",
    "avg_video_watch_pct",
    "early_attempts_count",
    "failure_streak_max",
]


def build_early_warning_features(df_inter: pd.DataFrame, df_students: pd.DataFrame) -> pd.DataFrame:
    """Extracts Weeks 1-3 leading indicators per student (zero future leakage)."""
    early = df_inter[df_inter["week"] <= 3].copy()
    rows = []

    for _, st in df_students.iterrows():
        sid = st["student_id"]
        sub = early[early["student_id"] == sid].sort_values("attempt_idx")
        if len(sub) == 0:
            rows.append({
                "student_id": sid,
                "early_accuracy": 0.0,
                "week1_2_acc_drop": 0.0,
                "avg_response_time": 120.0,
                "hint_rate": 0.5,
                "avg_video_watch_pct": 0.1,
                "early_attempts_count": 0,
                "failure_streak_max": 3,
                "dropped_out": int(st["dropped_out"]),
            })
            continue

        w1 = sub[sub["week"] == 1]["correct"].mean()
        w23 = sub[sub["week"].isin([2, 3])]["correct"].mean()
        w1_val = float(w1) if not np.isnan(w1) else float(sub["correct"].mean())
        w23_val = float(w23) if not np.isnan(w23) else w1_val

        # Max consecutive failure streak
        max_streak, cur_streak = 0, 0
        for c in sub["correct"].values:
            if c == 0:
                cur_streak += 1
                max_streak = max(max_streak, cur_streak)
            else:
                cur_streak = 0

        rows.append({
            "student_id": sid,
            "early_accuracy": round(float(sub["correct"].mean()), 4),
            "week1_2_acc_drop": round(w1_val - w23_val, 4),
            "avg_response_time": round(float(sub["response_time_sec"].mean()), 2),
            "hint_rate": round(float(sub["hint_used"].mean()), 4),
            "avg_video_watch_pct": round(float(sub["video_watch_pct"].mean()), 4),
            "early_attempts_count": int(len(sub)),
            "failure_streak_max": int(max_streak),
            "dropped_out": int(st["dropped_out"]),
        })

    return pd.DataFrame(rows)


def risk_tier_and_action(prob: float) -> Dict[str, str]:
    if prob >= 0.75:
        return {
            "risk_level": "CRITICAL",
            "action": "Immediate 1-on-1 mentor check-in call + unlock prerequisite bootcamp + UrduLish WhatsApp encouragement.",
        }
    elif prob >= 0.50:
        return {
            "risk_level": "HIGH",
            "action": "Auto-switch student to ZPD easy-win path (65-75% target) + trigger proactive Socratic AI Tutor check-in.",
        }
    elif prob >= 0.30:
        return {
            "risk_level": "MEDIUM",
            "action": "Assign targeted spaced-repetition refresher quiz + highlight key video timestamps.",
        }
    return {
        "risk_level": "LOW",
        "action": "Maintain adaptive ZPD progression and weekly streak recognition.",
    }


def train_and_evaluate_dropout_model() -> Dict[str, Any]:
    df_inter = pd.read_csv(LEARNER_DATA_DIR / "interactions.csv")
    df_students = pd.read_csv(LEARNER_DATA_DIR / "students.csv")
    df_feat = build_early_warning_features(df_inter, df_students)

    X = df_feat[FEATURE_COLS]
    y = df_feat["dropped_out"]

    X_train, X_test, y_train, y_test, idx_train, idx_test = train_test_split(
        X, y, df_feat["student_id"], test_size=0.20, stratify=y, random_state=RANDOM_SEED
    )

    model = lgb.LGBMClassifier(
        n_estimators=160,
        learning_rate=0.04,
        num_leaves=15,
        class_weight="balanced",
        random_state=RANDOM_SEED,
        verbose=-1,
    )
    model.fit(X_train, y_train)
    model.booster_.save_model(str(MODELS_DIR / "dropout_lgbm.txt"))

    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = (y_prob >= 0.50).astype(int)

    pr_auc = round(float(average_precision_score(y_test, y_prob)), 4)
    roc_auc = round(float(roc_auc_score(y_test, y_prob)), 4)
    f1 = round(float(f1_score(y_test, y_pred)), 4)

    # SHAP explanations
    explainer = shap.TreeExplainer(model)
    shap_vals = explainer.shap_values(X_test)
    if isinstance(shap_vals, list):
        shap_matrix = shap_vals[1]
    else:
        shap_matrix = shap_vals

    mean_abs_shap = {
        col: round(float(np.abs(shap_matrix[:, i]).mean()), 4)
        for i, col in enumerate(FEATURE_COLS)
    }
    sorted_shap = dict(sorted(mean_abs_shap.items(), key=lambda x: x[1], reverse=True))

    # Predict risk for all students + top SHAP reasons
    all_probs = model.predict_proba(X)[:, 1]
    all_shap = explainer.shap_values(X)
    all_shap_mat = all_shap[1] if isinstance(all_shap, list) else all_shap

    student_risks = []
    for i in range(len(df_feat)):
        prob = float(all_probs[i])
        tier = risk_tier_and_action(prob)
        top_idx = np.argsort(np.abs(all_shap_mat[i]))[::-1][:2]
        drivers = [
            f"{FEATURE_COLS[j]} ({'+' if all_shap_mat[i, j] > 0 else ''}{all_shap_mat[i, j]:.2f})"
            for j in top_idx
        ]
        student_risks.append({
            "student_id": df_feat.iloc[i]["student_id"],
            "dropout_prob": round(prob, 4),
            "risk_level": tier["risk_level"],
            "recommended_action": tier["action"],
            "top_shap_drivers": drivers,
        })

    with open(LEARNER_DATA_DIR / "dropout_predictions.json", "w", encoding="utf-8") as f:
        json.dump(student_risks, f, indent=2)

    report = {
        "model": "LightGBM Early-Warning Classifier (Weeks 1-3 Features)",
        "test_size": int(len(X_test)),
        "pr_auc": pr_auc,
        "roc_auc": roc_auc,
        "f1_score": f1,
        "global_shap_importance": sorted_shap,
        "risk_tier_distribution": {
            lvl: sum(1 for r in student_risks if r["risk_level"] == lvl)
            for lvl in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        },
        "risk_action_playbook": {
            lvl: risk_tier_and_action(val)["action"]
            for lvl, val in [("CRITICAL", 0.85), ("HIGH", 0.60), ("MEDIUM", 0.35), ("LOW", 0.10)]
        },
    }
    with open(RESULTS_DIR / "day2_dropout_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
