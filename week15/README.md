# Week 15 Capstone: RaftarExpress — AI Last-Mile Logistics Platform (Lahore)

[![Python](https://img.shields.io/badge/Python-3.13-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![H3](https://img.shields.io/badge/Geospatial-Uber%20H3%20Res8-0284C7.svg)](src/day1/h3_indexing.py)
[![OR-Tools](https://img.shields.io/badge/Optimization-Google%20OR--Tools%20VRP-16A34A.svg)](src/day3/ortools_vrp.py)
[![Docker](https://img.shields.io/badge/Docker-OSRM%20%2B%20Valhalla%20%2B%20PostGIS-2496ED.svg)](docker/docker-compose.yml)

**Client**: RaftarExpress (Lahore, 25,000 orders/day, 800 motorbike riders)  
**Data Ethics**: Strictly OpenStreetMap area centroids & synthetic order/rider simulations. Zero real customer PII.

---

## 1. Completed Modules (Days 1–3)

### Day 1 — Geospatial Foundation, Address Intelligence & Data Generation
- **Lahore Road Network & Travel-Time Matrices (`src/day1/road_network.py`, `docker/docker-compose.yml`)**: OSMnx/arterial road routing + OSRM & Valhalla Docker stack; quantifies real road distance vs straight-line Haversine circuity across Lahore.
- **H3 Spatial Indexing (`src/day1/h3_indexing.py`)**: Maps hubs, 12,000 orders, and 800 riders to **H3 Resolution 8** (~0.737 km², ~461m edge — ideal for 3–5 min motorbike dispatch micro-zones) and renders interactive [`results/eda/lahore_h3_heatmap.html`](results/eda/lahore_h3_heatmap.html).
- **Address Intelligence (`src/day1/address_intelligence.py`)**: Normalizes messy Pakistani Roman-Urdu abbreviations (`H#`, `St`, `Blk`, `nr`, `Gulbrg`, `LHR`), extracts `{house, street, block, area, landmark}`, matches Lahore landmarks, assigns confidence scores, and benchmarks **200 labelled addresses** (`% within 100 m`).
- **60-Day Synthetic Generator & PostGIS/DuckDB Store (`src/day1/data_generator.py`, `docker/postgis_schema.sql`)**: Models lunch/dinner peaks, Ramadan Iftar/Sehri shifts, Monsoon rain, sale days, traffic congestion, and COD refusals ([docs/day1_data_assumptions.md](docs/day1_data_assumptions.md)).
- **Geospatial EDA (`src/day1/geospatial_eda.py`, `notebooks/01_Day1_RaftarExpress_Geospatial_EDA.ipynb`)**: Area delivery times, late/COD refusal hotspots, and hourly peak supply vs demand charts with one-line insights.

### Day 2 — ETA Prediction, Demand Forecasting, COD Risk & Prep Time
- **ETA + P50/P90 Quantiles (`src/day2/eta_model.py`)**: Compares OSRM Baseline vs Linear Regression, LightGBM, and XGBoost (`MAE` & `±5 min` accuracy), calibrates P50/P90 customer intervals (`"30–40 min"`), and simulates live ETA updates.
- **H3 Hourly Demand Forecasting (`src/day2/demand_forecasting.py`)**: 24-hour ahead H3 Res-8 demand forecast comparing Seasonal Naive vs LightGBM (handling Ramadan, sale days, and rain) using **WAPE**.
- **COD Failed-Delivery Risk (`src/day2/cod_risk_model.py`)**: Class-balanced LightGBM reporting **PR-AUC**, **Recall@Top 10%**, **SHAP** drivers, and per-tier interventions (WhatsApp OTP / Prepaid switch / IVR slot).
- **Prep-Time JIT Dispatch (`src/day2/prep_time_model.py`)**: Predicts restaurant prep time and measures rider waiting time saved by delaying dispatch (`predicted_prep - travel_time`).

### Day 3 — Route Optimization with Google OR-Tools
- **Mathematical VRP Formulation (`docs/day3_vrp_formulation.md`)**: Formal MILP formulation (CVRP, VRPTW, PDP, MDVRP) and NP-hardness explanation.
- **Baselines vs OR-Tools (`src/day3/vrp_baselines.py`, `src/day3/ortools_vrp.py`)**: Compares Rider-Chosen, Nearest Neighbour, and 2-Opt against **OR-Tools VRP** (Guided Local Search & Tabu Search, 25 kg bike capacity, before-1pm priority time windows, pickup-delivery pairs), achieving **>= 15% fewer km** than baseline.
- **Rolling-Horizon Batching & Fairness Trade-Off (`src/day3/batching_and_fairness.py`)**: Directional sector batching, mid-shift cancellation re-optimization with route stability tracking, prayer/meal breaks, high-risk COD buffers, and Cost vs On-Time % vs Fairness trade-off chart (`results/eda/vrp_fairness_tradeoff.png`).

---

## 2. Quick Start & Verification

```bash
pip install -r week15/requirements.txt

python -m week15.src.day1.run_day1
python -m week15.src.day2.run_day2
python -m week15.src.day3.run_day3
python -m pytest week15/tests/test_week15_all.py -v
```
