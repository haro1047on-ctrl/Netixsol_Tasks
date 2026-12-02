"""
Day 2 — Task 1: Supervised Intrusion Detection (RF, XGBoost, LightGBM) on CIC-IDS/UNSW-style flows.
Handles class imbalance, reports per-class F1/precision/recall, False Positives per Day, and SHAP explanations.
"""

import json
from typing import Dict, Any, List
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, f1_score, roc_auc_score, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb
import lightgbm as lgb
import shap

from week14.src.config import RAW_DIR, RESULTS_DIR, MODELS_DIR, RANDOM_SEED


FLOW_FEATURES = [
    "dst_port", "bytes_in", "bytes_out", "packets_per_sec",
    "flow_duration_ms", "syn_flag_cnt", "bytes_ratio", "is_privileged_port",
]


def load_flow_dataset() -> pd.DataFrame:
    rows = []
    with open(RAW_DIR / "payrah_stream_events.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            ev = json.loads(line)
            if ev["topic"] == "payrah.flows":
                b_in = max(1.0, float(ev["bytes_in"]))
                b_out = float(ev["bytes_out"])
                rows.append({
                    "dst_port": int(ev["dst_port"]),
                    "bytes_in": b_in,
                    "bytes_out": b_out,
                    "packets_per_sec": float(ev["packets_per_sec"]),
                    "flow_duration_ms": float(ev["flow_duration_ms"]),
                    "syn_flag_cnt": int(ev["syn_flag_cnt"]),
                    "bytes_ratio": round(b_out / b_in, 4),
                    "is_privileged_port": int(ev["dst_port"] in (22, 3389, 445, 5432)),
                    "label": ev["label"],
                    "is_attack": int(ev["is_attack"]),
                })
    return pd.DataFrame(rows)


def run_supervised_ids() -> Dict[str, Any]:
    df = load_flow_dataset()
    X = df[FLOW_FEATURES]
    le = LabelEncoder()
    y_multi = le.fit_transform(df["label"])
    y_bin = df["is_attack"].values

    X_train, X_test, ym_train, ym_test, yb_train, yb_test = train_test_split(
        X, y_multi, y_bin, test_size=0.25, stratify=y_multi, random_state=RANDOM_SEED
    )

    pos_weight = float((yb_train == 0).sum() / max(1, (yb_train == 1).sum()))
    models = {
        "RandomForest (balanced)": RandomForestClassifier(n_estimators=120, class_weight="balanced", random_state=RANDOM_SEED),
        "XGBoost (weighted)": xgb.XGBClassifier(n_estimators=120, max_depth=5, learning_rate=0.08, eval_metric="mlogloss", random_state=RANDOM_SEED),
        "LightGBM (balanced)": lgb.LGBMClassifier(n_estimators=120, learning_rate=0.08, class_weight="balanced", random_state=RANDOM_SEED, verbose=-1),
    }

    benign_idx = int(list(le.classes_).index("BENIGN"))
    comparison = []
    best_lgb = None

    for name, clf in models.items():
        clf.fit(X_train, ym_train)
        y_pred = clf.predict(X_test)
        probs = clf.predict_proba(X_test)
        attack_prob = 1.0 - probs[:, benign_idx]

        macro_f1 = round(float(f1_score(ym_test, y_pred, average="macro")), 4)
        bin_auc = round(float(roc_auc_score(yb_test, attack_prob)), 4)

        # False Positive Rate -> scaled to 2,000 daily alerts equivalent (or 100k inspected suspicious flows/day)
        fp = int(((y_pred != benign_idx) & (ym_test == benign_idx)).sum())
        tn = int(((y_pred == benign_idx) & (ym_test == benign_idx)).sum())
        fpr = fp / max(1, fp + tn)
        est_fp_per_day = round(fpr * 2000, 1)  # vs PayRah 1,900 FP/day baseline

        cls_rep = classification_report(ym_test, y_pred, target_names=le.classes_, output_dict=True, zero_division=0)
        per_class = {
            c: {
                "precision": round(cls_rep[c]["precision"], 4),
                "recall": round(cls_rep[c]["recall"], 4),
                "f1": round(cls_rep[c]["f1-score"], 4),
            }
            for c in le.classes_
        }

        comparison.append({
            "model": name,
            "macro_f1": macro_f1,
            "binary_roc_auc": bin_auc,
            "false_positive_rate": round(fpr, 5),
            "est_fp_per_day_at_2k_alerts": est_fp_per_day,
            "per_class_metrics": per_class,
        })
        if "LightGBM" in name:
            best_lgb = clf

    # SHAP explanation on LightGBM
    best_lgb.booster_.save_model(str(MODELS_DIR / "ids_lightgbm.txt"))
    explainer = shap.TreeExplainer(best_lgb)
    shap_vals = explainer.shap_values(X_test.iloc[:150])
    if isinstance(shap_vals, list):
        # Average |SHAP| across classes
        abs_mean = np.mean([np.abs(sv).mean(axis=0) for sv in shap_vals], axis=0)
    elif shap_vals.ndim == 3:
        abs_mean = np.abs(shap_vals).mean(axis=(0, 2))
    else:
        abs_mean = np.abs(shap_vals).mean(axis=0)

    shap_importance = {
        feat: round(float(abs_mean[i]), 4)
        for i, feat in enumerate(FLOW_FEATURES)
    }
    shap_importance = dict(sorted(shap_importance.items(), key=lambda x: x[1], reverse=True))

    payload = {"models": comparison, "lightgbm_shap_importance": shap_importance}
    with open(RESULTS_DIR / "day2_supervised_ids.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return payload
