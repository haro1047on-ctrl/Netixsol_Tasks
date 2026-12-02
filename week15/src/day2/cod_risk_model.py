"""
Day 2 — Task 4: COD Failed-Delivery Risk Classifier (Class Imbalance + PR-AUC + Recall@Top10% + SHAP + Actions).
"""

import json
from typing import Dict, Any
import duckdb
import numpy as np
import lightgbm as lgb
import shap
from sklearn.metrics import average_precision_score, roc_auc_score

from week15.src.config import DUCKDB_GIS_PATH, RESULTS_DIR, RANDOM_SEED


COD_FEATURES = [
    "order_value_pkr",
    "cust_prev_refusals",
    "phone_confirmed",
    "hour_of_day",
    "is_rain",
    "road_distance_km",
    "prep_time_min",
    "geocode_confidence",
]


def cod_action_for_risk(prob: float) -> Dict[str, str]:
    if prob >= 0.45:
        return {"risk_tier": "HIGH", "action": "Require WhatsApp OTP confirmation or switch high-ticket COD to Digital Prepaid."}
    elif prob >= 0.22:
        return {"risk_tier": "MEDIUM", "action": "Trigger automated IVR confirmation call & offer daytime delivery time slot."}
    return {"risk_tier": "LOW", "action": "Standard RaftarExpress dispatch."}


def run_cod_risk_model() -> Dict[str, Any]:
    con = duckdb.connect(str(DUCKDB_GIS_PATH), read_only=True)
    df = con.execute("SELECT * FROM orders WHERE payment_method='COD' ORDER BY day_index").df()
    con.close()

    train_df = df[df["day_index"] < 48]
    test_df = df[df["day_index"] >= 48]

    X_tr, y_tr = train_df[COD_FEATURES], train_df["cod_refused"].values
    X_te, y_te = test_df[COD_FEATURES], test_df["cod_refused"].values

    clf = lgb.LGBMClassifier(
        n_estimators=150,
        learning_rate=0.05,
        class_weight="balanced",
        random_state=RANDOM_SEED,
        verbose=-1,
    )
    clf.fit(X_tr, y_tr)
    probs = clf.predict_proba(X_te)[:, 1]

    pr_auc = round(float(average_precision_score(y_te, probs)), 4)
    roc_auc = round(float(roc_auc_score(y_te, probs)), 4)

    # Recall at Top 10% highest-risk COD orders
    k10 = max(1, int(len(probs) * 0.10))
    top_10_idx = np.argsort(probs)[::-1][:k10]
    recall_top10 = round(float(y_te[top_10_idx].sum() / max(1, y_te.sum()) * 100), 2)

    # SHAP explanations
    explainer = shap.TreeExplainer(clf)
    sv = explainer.shap_values(X_te.iloc[:200])
    sv_mat = sv[1] if isinstance(sv, list) else sv
    shap_imp = {
        COD_FEATURES[i]: round(float(np.abs(sv_mat[:, i]).mean()), 4)
        for i in range(len(COD_FEATURES))
    }
    shap_imp = dict(sorted(shap_imp.items(), key=lambda x: x[1], reverse=True))

    report = {
        "cod_test_orders": int(len(y_te)),
        "cod_refusal_base_rate_pct": round(float(y_te.mean() * 100), 2),
        "pr_auc": pr_auc,
        "roc_auc": roc_auc,
        "recall_at_top_10_pct": recall_top10,
        "global_shap_drivers": shap_imp,
        "risk_tier_playbook": {
            tier: cod_action_for_risk(val)["action"]
            for tier, val in [("HIGH", 0.65), ("MEDIUM", 0.30), ("LOW", 0.08)]
        },
    }
    with open(RESULTS_DIR / "day2_cod_risk.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
