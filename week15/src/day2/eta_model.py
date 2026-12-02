"""
Day 2 — Tasks 1 & 2: Delivery ETA Prediction & Quantile Uncertainty (P50 / P90).
Compares OSRM Baseline vs Linear Regression, LightGBM, and XGBoost on MAE and % within +/- 5 min.
Fits P50/P90 LightGBM Quantile Regressors, verifies calibration, and formats customer ranges ("30-40 min").
"""

import json
from typing import Dict, Any
import duckdb
import numpy as np
import lightgbm as lgb
import xgboost as xgb
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

from week15.src.config import DUCKDB_GIS_PATH, RESULTS_DIR, MODELS_DIR, RANDOM_SEED


ETA_FEATURES = [
    "road_distance_km",
    "osrm_travel_time_min",
    "hour_of_day",
    "is_ramadan",
    "is_rain",
    "is_sale_day",
    "prep_time_min",
    "rider_hist_speed",
    "stops_before",
    "weight_kg",
]


def format_customer_eta_range(p50: float, p90: float) -> str:
    lo = max(8, int(round(p50 / 5.0) * 5))
    hi = max(lo + 5, int(round(p90 / 5.0) * 5))
    return f"{lo}–{hi} min"


def run_eta_models() -> Dict[str, Any]:
    con = duckdb.connect(str(DUCKDB_GIS_PATH), read_only=True)
    df = con.execute("SELECT * FROM orders ORDER BY day_index, hour_of_day").df()
    con.close()

    # Temporal split: Days 0-47 train, Days 48-59 test
    train_df = df[df["day_index"] < 48]
    test_df = df[df["day_index"] >= 48]

    X_tr, y_tr = train_df[ETA_FEATURES], train_df["delivery_time_min"].values
    X_te, y_te = test_df[ETA_FEATURES], test_df["delivery_time_min"].values

    # 1. OSRM Baseline (osrm_travel_time_min directly)
    pred_osrm = test_df["osrm_travel_time_min"].values

    # 2. Linear Regression
    lr = LinearRegression().fit(X_tr, y_tr)
    pred_lr = lr.predict(X_te)

    # 3. LightGBM
    lgbm = lgb.LGBMRegressor(n_estimators=180, learning_rate=0.05, num_leaves=31, random_state=RANDOM_SEED, verbose=-1)
    lgbm.fit(X_tr, y_tr)
    pred_lgb = lgbm.predict(X_te)
    lgbm.booster_.save_model(str(MODELS_DIR / "eta_lightgbm.txt"))

    # 4. XGBoost
    xgbm = xgb.XGBRegressor(n_estimators=180, max_depth=5, learning_rate=0.05, random_state=RANDOM_SEED)
    xgbm.fit(X_tr, y_tr)
    pred_xgb = xgbm.predict(X_te)

    def _eval(name: str, preds: np.ndarray) -> Dict[str, Any]:
        mae = round(float(mean_absolute_error(y_te, preds)), 3)
        within_5 = round(float(np.mean(np.abs(y_te - preds) <= 5.0) * 100), 2)
        return {"model": name, "mae_min": mae, "within_plus_minus_5min_pct": within_5}

    comparison = [
        _eval("OSRM Raw Travel-Time Baseline", pred_osrm),
        _eval("Linear Regression", pred_lr),
        _eval("LightGBM Regressor", pred_lgb),
        _eval("XGBoost Regressor", pred_xgb),
    ]

    # Task 2: P50 / P90 Quantile Regression with Calibration Check
    q50 = lgb.LGBMRegressor(objective="quantile", alpha=0.50, n_estimators=150, learning_rate=0.05, random_state=RANDOM_SEED, verbose=-1).fit(X_tr, y_tr)
    q90 = lgb.LGBMRegressor(objective="quantile", alpha=0.90, n_estimators=150, learning_rate=0.05, random_state=RANDOM_SEED, verbose=-1).fit(X_tr, y_tr)

    p50_pred = q50.predict(X_te)
    p90_pred = np.maximum(p50_pred + 2.0, q90.predict(X_te))

    p50_cov = round(float(np.mean(y_te <= p50_pred) * 100), 2)
    p90_cov = round(float(np.mean(y_te <= p90_pred) * 100), 2)

    # Live ETA update simulation (as stops_before drops from 3 -> 0)
    sample_row = X_te.iloc[[0]].copy()
    live_updates = []
    for stops_rem in [3, 2, 1, 0]:
        sample_row["stops_before"] = stops_rem
        s_p50 = float(q50.predict(sample_row)[0]) - (3 - stops_rem) * 2.5
        s_p90 = max(s_p50 + 4.0, float(q90.predict(sample_row)[0]) - (3 - stops_rem) * 2.5)
        live_updates.append({
            "stops_remaining": stops_rem,
            "p50_min": round(s_p50, 1),
            "p90_min": round(s_p90, 1),
            "customer_message": f"Your RaftarExpress rider is {stops_rem} stops away — ETA {format_customer_eta_range(s_p50, s_p90)}",
        })

    report = {
        "model_comparison": comparison,
        "quantile_calibration": {
            "p50_empirical_coverage_pct": p50_cov,
            "p90_empirical_coverage_pct": p90_cov,
            "target_p50_pct": 50.0,
            "target_p90_pct": 90.0,
        },
        "live_eta_update_demo": live_updates,
    }
    with open(RESULTS_DIR / "day2_eta_models.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
