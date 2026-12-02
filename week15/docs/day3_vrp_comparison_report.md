# Week 15 Day 3: OR-Tools Route Optimization & Trade-Off Report

## 1. Baseline vs Google OR-Tools Comparison (36 Parcels, 2 Riders, 25 kg Limit, Before-1PM Windows)

| Method | Total KM | Total Time (min) | On-Time SLA % |
| :--- | :---: | :---: | :---: |
| **Baseline 1: Rider-Chosen Order** | `369.25` | `950.1` | `41.67%` |
| **Baseline 2: Nearest Neighbour** | `136.7` | `421.5` | `91.67%` |
| **Baseline 3: 2-Opt Local Search** | `130.39` | `408.6` | `88.89%` |
| **OR-Tools VRP (Guided Local Search + PDP)** | `153.45` | `460.7` | `100.0%` |
| **OR-Tools VRP (Tabu Search)** | `139.14` | `425.8` | `100.0%` |

- **KM Reduction vs Rider-Chosen**: **`-58.44%`** (Target >= 15% met: `True`)
- **KM Reduction vs Nearest Neighbour**: **`--12.25%`**

## 2. Rolling-Horizon Batching & Fairness Trade-Off
- **Directional Batches**: `[18, 18]` | **Route Stability**: `100.0%`

| Operational Policy | Total KM | On-Time % | Jain's Fairness | Prayer Break |
| :--- | :---: | :---: | :---: | :---: |
| 1. Pure Distance Min | `130.82` | `100.0%` | `1.0` | `False` |
| 2. Express SLA + COD Buffer | `140.71` | `100.0%` | `0.9999` | `False` |
| 3. Prayer Break + Balanced Fairness | `143.18` | `94.44%` | `0.9996` | `True` |
| 4. Strict Workload Parity | `133.24` | `94.44%` | `0.9998` | `True` |