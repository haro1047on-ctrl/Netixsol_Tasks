"""
Comprehensive Pytest Suite covering Week 15 Days 1-3:
- Day 1: Road vs Straight-Line circuity, H3 Res-8 heatmaps, Address Intelligence >=80% within 100m, 60-day DuckDB GIS
- Day 2: ETA MAE & P50/P90 calibration, H3 Demand Forecasting WAPE, COD Risk PR-AUC & Top10% Recall, Prep-Time Wait Saved
- Day 3: VRP Baselines vs Google OR-Tools (>=15% km reduction), Rolling Batching, Fairness & Trade-off chart
"""

import json
from week15.src.config import RESULTS_DIR, EDA_DIR, NOTEBOOKS_DIR, DUCKDB_GIS_PATH
from week15.src.day1.address_intelligence import AddressIntelligencePipeline


def test_day1_geospatial_address_and_eda():
    assert DUCKDB_GIS_PATH.exists()
    assert (NOTEBOOKS_DIR / "01_Day1_RaftarExpress_Geospatial_EDA.ipynb").exists()
    assert (EDA_DIR / "lahore_h3_heatmap.html").exists()

    road = json.loads((RESULTS_DIR / "day1_road_vs_straight.json").read_text(encoding="utf-8"))
    assert road["mean_circuity_ratio"] > 1.15

    addr = json.loads((RESULTS_DIR / "day1_address_eval_200.json").read_text(encoding="utf-8"))
    assert addr["labelled_addresses_evaluated"] == 200
    assert addr["address_intelligence_pipeline"]["within_100m_pct"] > addr["baseline_area_geocoder"]["within_100m_pct"]

    parsed = AddressIntelligencePipeline.geocode("H# 14-B, St 5, Blk K, nr Liberty Market, Gulbrg, LHR")
    assert parsed["confidence"] >= 0.85


def test_day2_eta_demand_cod_and_prep():
    eta = json.loads((RESULTS_DIR / "day2_eta_models.json").read_text(encoding="utf-8"))
    assert len(eta["model_comparison"]) == 4
    assert eta["quantile_calibration"]["p90_empirical_coverage_pct"] >= 82.0

    dem = json.loads((RESULTS_DIR / "day2_demand_forecast.json").read_text(encoding="utf-8"))
    assert dem["lightgbm_wape_pct"] <= dem["seasonal_naive_wape_pct"]

    cod = json.loads((RESULTS_DIR / "day2_cod_risk.json").read_text(encoding="utf-8"))
    assert cod["pr_auc"] > 0.18 and cod["recall_at_top_10_pct"] > 15.0

    prep = json.loads((RESULTS_DIR / "day2_prep_time.json").read_text(encoding="utf-8"))
    assert prep["wait_time_saved_min_per_order"] > 0


def test_day3_vrp_ortools_and_fairness():
    vrp = json.loads((RESULTS_DIR / "day3_vrp_results.json").read_text(encoding="utf-8"))
    assert vrp["target_15_pct_met"] is True
    assert vrp["km_reduction_vs_rider_chosen_pct"] >= 15.0
    assert (EDA_DIR / "vrp_fairness_tradeoff.png").exists()
