"""
Day 2 — Task 5 & Runner: Restaurant Prep-Time Prediction (Rider Dispatch Timing & Wait Time Saved).
"""

import json
from typing import Dict, Any
import duckdb
import numpy as np
import lightgbm as lgb
from sklearn.metrics import mean_absolute_error

from week15.src.config import DUCKDB_GIS_PATH, RESULTS_DIR, DOCS_DIR, RANDOM_SEED
from week15.src.day2.eta_model import run_eta_models
from week15.src.day2.demand_forecasting import run_demand_forecasting
from week15.src.day2.cod_risk_model import run_cod_risk_model


PREP_FEATURES = ["hour_of_day", "item_count", "is_sale_day", "is_ramadan", "is_rain", "order_value_pkr"]


def run_prep_time_model() -> Dict[str, Any]:
    con = duckdb.connect(str(DUCKDB_GIS_PATH), read_only=True)
    df = con.execute("SELECT * FROM orders ORDER BY day_index").df()
    con.close()

    tr = df[df["day_index"] < 48]
    te = df[df["day_index"] >= 48]

    X_tr, y_tr = tr[PREP_FEATURES], tr["prep_time_min"].values
    X_te, y_te = te[PREP_FEATURES], te["prep_time_min"].values

    mdl = lgb.LGBMRegressor(n_estimators=120, learning_rate=0.05, random_state=RANDOM_SEED, verbose=-1)
    mdl.fit(X_tr, y_tr)
    pred_prep = mdl.predict(X_te)
    mae = round(float(mean_absolute_error(y_te, pred_prep)), 3)

    # Naive dispatch: send rider immediately (t=0); waits max(0, actual_prep - rider_approach_min)
    # Smart dispatch: send rider at max(0, predicted_prep - rider_approach_min)
    rider_approach_min = 6.0
    naive_wait = np.maximum(0.0, y_te - rider_approach_min)
    smart_arrival = np.maximum(0.0, pred_prep - rider_approach_min) + rider_approach_min
    smart_wait = np.maximum(0.0, y_te - smart_arrival)

    avg_naive_wait = round(float(naive_wait.mean()), 2)
    avg_smart_wait = round(float(smart_wait.mean()), 2)
    saved_per_order = round(avg_naive_wait - avg_smart_wait, 2)
    daily_hours_saved_at_25k = round(saved_per_order * 25000 / 60.0, 1)

    report = {
        "prep_time_mae_min": mae,
        "naive_immediate_dispatch_avg_wait_min": avg_naive_wait,
        "smart_jit_dispatch_avg_wait_min": avg_smart_wait,
        "wait_time_saved_min_per_order": saved_per_order,
        "projected_rider_hours_saved_per_day_25k": daily_hours_saved_at_25k,
    }
    with open(RESULTS_DIR / "day2_prep_time.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report


def run_day2() -> dict:
    print("=" * 70)
    print("WEEK 15 DAY 2: ETA, QUANTILES, H3 DEMAND, COD RISK & PREP TIME")
    print("=" * 70)

    eta_res = run_eta_models()
    print("[1/4] ETA Model Comparison:")
    for m in eta_res["model_comparison"]:
        print(f"  - {m['model']:30s} | MAE={m['mae_min']} min | Within +-5m={m['within_plus_minus_5min_pct']}%")
    print(f"      Quantile Coverage: P50={eta_res['quantile_calibration']['p50_empirical_coverage_pct']}% | P90={eta_res['quantile_calibration']['p90_empirical_coverage_pct']}%")

    dem_res = run_demand_forecasting()
    print(f"[2/4] H3 Demand Forecasting (24h): Seasonal Naive WAPE={dem_res['seasonal_naive_wape_pct']}% -> LightGBM WAPE={dem_res['lightgbm_wape_pct']}%.")

    cod_res = run_cod_risk_model()
    print(f"[3/4] COD Refusal Risk: PR-AUC={cod_res['pr_auc']} | ROC-AUC={cod_res['roc_auc']} | Recall@Top10%={cod_res['recall_at_top_10_pct']}%.")

    prep_res = run_prep_time_model()
    print(f"[4/4] Prep-Time JIT Dispatch: MAE={prep_res['prep_time_mae_min']}m | Wait Saved={prep_res['wait_time_saved_min_per_order']} min/order ({prep_res['projected_rider_hours_saved_per_day_25k']} rider hrs/day).")

    _write_day2_report(eta_res, dem_res, cod_res, prep_res)
    out = {"eta": eta_res, "demand": dem_res, "cod_risk": cod_res, "prep_time": prep_res}
    with open(RESULTS_DIR / "day2_summary.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return out


def _write_day2_report(eta_res, dem_res, cod_res, prep_res):
    lines = [
        "# Week 15 Day 2: ETA, Demand Forecasting, COD Risk & Prep-Time Report",
        "",
        "## 1. ETA Model Comparison & P50/P90 Calibration",
        "",
        "| Model | MAE (min) | Within ±5 min |",
        "| :--- | :---: | :---: |",
    ]
    for m in eta_res["model_comparison"]:
        lines.append(f"| **{m['model']}** | `{m['mae_min']}` | `{m['within_plus_minus_5min_pct']}%` |")
    lines.extend([
        f"\n- **Quantile Calibration**: P50 empirical coverage = `{eta_res['quantile_calibration']['p50_empirical_coverage_pct']}%`, P90 empirical coverage = `{eta_res['quantile_calibration']['p90_empirical_coverage_pct']}%`.",
        "",
        "## 2. H3 Hourly Demand Forecasting (Next 24 Hours)",
        f"- **Seasonal Naive WAPE**: `{dem_res['seasonal_naive_wape_pct']}%` -> **LightGBM WAPE**: **`{dem_res['lightgbm_wape_pct']}%`** (`-{dem_res['wape_improvement_pct_pts']} pts`).",
        "",
        "## 3. COD Failed-Delivery Risk Model",
        f"- **PR-AUC**: `{cod_res['pr_auc']}` | **ROC-AUC**: `{cod_res['roc_auc']}` | **Recall@Top 10%**: `{cod_res['recall_at_top_10_pct']}%`",
        "",
        "## 4. Restaurant Prep-Time JIT Dispatch",
        f"- **Prep-Time MAE**: `{prep_res['prep_time_mae_min']} min` | **Rider Wait Saved**: `{prep_res['wait_time_saved_min_per_order']} min/order` (`{prep_res['projected_rider_hours_saved_per_day_25k']} hrs/day` at 25,000 orders/day).",
    ])
    with open(DOCS_DIR / "day2_predictions_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run_day2()
