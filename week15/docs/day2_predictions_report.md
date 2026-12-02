# Week 15 Day 2: ETA, Demand Forecasting, COD Risk & Prep-Time Report

## 1. ETA Model Comparison & P50/P90 Calibration

| Model | MAE (min) | Within ±5 min |
| :--- | :---: | :---: |
| **OSRM Raw Travel-Time Baseline** | `14.912` | `4.27%` |
| **Linear Regression** | `2.063` | `93.61%` |
| **LightGBM Regressor** | `1.723` | `97.71%` |
| **XGBoost Regressor** | `1.718` | `97.8%` |

- **Quantile Calibration**: P50 empirical coverage = `48.79%`, P90 empirical coverage = `89.72%`.

## 2. H3 Hourly Demand Forecasting (Next 24 Hours)
- **Seasonal Naive WAPE**: `127.19%` -> **LightGBM WAPE**: **`118.14%`** (`-9.05 pts`).

## 3. COD Failed-Delivery Risk Model
- **PR-AUC**: `0.2292` | **ROC-AUC**: `0.718` | **Recall@Top 10%**: `26.62%`

## 4. Restaurant Prep-Time JIT Dispatch
- **Prep-Time MAE**: `2.044 min` | **Rider Wait Saved**: `10.83 min/order` (`4512.5 hrs/day` at 25,000 orders/day).