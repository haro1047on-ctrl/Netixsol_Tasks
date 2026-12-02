"""
Day 2 — Task 3: Hourly Demand Forecasting per H3 Hexagon (Next 24 Hours).
Compares Seasonal Naive vs LightGBM handling Ramadan, sale days, and rain, reporting WAPE.
"""

import json
from typing import Dict, Any
import duckdb
import numpy as np
import pandas as pd
import lightgbm as lgb

from week15.src.config import DUCKDB_GIS_PATH, RESULTS_DIR, RANDOM_SEED


def compute_wape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    denom = float(np.sum(np.abs(y_true)))
    if denom == 0:
        return 0.0
    return round(float(np.sum(np.abs(y_true - y_pred)) / denom * 100), 2)


def run_demand_forecasting() -> Dict[str, Any]:
    con = duckdb.connect(str(DUCKDB_GIS_PATH), read_only=True)
    df = con.execute("SELECT day_index, hour_of_day, hub_id, dropoff_h3_res8, is_ramadan, is_rain, is_sale_day FROM orders").df()
    con.close()

    # Aggregate to H3 Res-7 parent dispatch zones (or top active H3 Res-8 hub clusters)
    # Using parent H3 Res-7 (~5.16 km^2 dispatch sectors) gives dense hourly counts across 60 days
    import h3
    df["h3_zone"] = df["dropoff_h3_res8"].map(lambda c: h3.cell_to_parent(c, 7) if hasattr(h3, "cell_to_parent") else h3.h3_to_parent(c, 7))
    top_zones = df["h3_zone"].value_counts().head(12).index.tolist()
    df_sub = df[df["h3_zone"].isin(top_zones)]

    agg = df_sub.groupby(["day_index", "hour_of_day", "h3_zone"]).size().reset_index(name="orders")
    day_flags = df.groupby("day_index")[["is_ramadan", "is_rain", "is_sale_day"]].max().reset_index()

    grid = pd.MultiIndex.from_product([range(60), range(24), top_zones], names=["day_index", "hour_of_day", "h3_zone"]).to_frame(index=False)
    panel = grid.merge(agg, on=["day_index", "hour_of_day", "h3_zone"], how="left").fillna({"orders": 0})
    panel = panel.merge(day_flags, on="day_index", how="left").fillna(0)

    hex_to_id = {h: i for i, h in enumerate(top_zones)}
    panel["hex_id"] = panel["h3_zone"].map(hex_to_id)
    panel = panel.sort_values(["h3_zone", "day_index", "hour_of_day"]).reset_index(drop=True)

    panel["lag_24h"] = panel.groupby("h3_zone")["orders"].shift(24).fillna(0)
    panel["lag_7d_mean"] = panel.groupby(["h3_zone", "hour_of_day"])["orders"].transform(lambda s: s.shift(1).rolling(7, min_periods=1).mean()).fillna(0)

    # Evaluate next-24h rolling forecasts across last 7 days (Days 53..59)
    train_p = panel[panel["day_index"] < 53]
    test_p = panel[panel["day_index"] >= 53]

    y_te = test_p["orders"].values
    pred_naive = test_p["lag_24h"].values

    feats = ["hour_of_day", "hex_id", "is_ramadan", "is_rain", "is_sale_day", "lag_24h", "lag_7d_mean"]
    mdl = lgb.LGBMRegressor(objective="poisson", n_estimators=180, learning_rate=0.05, num_leaves=24, random_state=RANDOM_SEED, verbose=-1)
    mdl.fit(train_p[feats], train_p["orders"].values)
    pred_lgb = np.maximum(0.0, mdl.predict(test_p[feats]))

    wape_naive = compute_wape(y_te, pred_naive)
    wape_lgb = compute_wape(y_te, pred_lgb)

    report = {
        "forecast_horizon": "Next 24 hours (evaluated over Days 53-59 across Top 12 H3 Dispatch Hex Zones)",
        "seasonal_naive_wape_pct": wape_naive,
        "lightgbm_wape_pct": wape_lgb,
        "wape_improvement_pct_pts": round(wape_naive - wape_lgb, 2),
        "sample_hex_forecast": [
            {"h3_zone": test_p.iloc[i]["h3_zone"], "hour": int(test_p.iloc[i]["hour_of_day"]), "actual": float(y_te[i]), "predicted_lgb": round(float(pred_lgb[i]), 2)}
            for i in range(5)
        ],
    }
    with open(RESULTS_DIR / "day2_demand_forecast.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
