"""
Day 3 Master Runner:
1. VRP Baselines (Rider-Chosen, Nearest Neighbour, 2-Opt)
2. OR-Tools VRP (Guided Local Search vs Tabu Search + Pickup/Delivery) -> Verify >=15% km reduction
3. Rolling-Horizon Batching, Cancellations & Stability
4. Fairness, Prayer/Meal Breaks, COD Buffer & Trade-Off Chart
"""

import json
from week15.src.config import RESULTS_DIR, DOCS_DIR
from week15.src.day3.vrp_baselines import (
    generate_vrp_instance,
    evaluate_routes,
    solve_rider_chosen_baseline,
    solve_nearest_neighbour,
    solve_two_opt,
)
from week15.src.day3.ortools_vrp import solve_ortools_vrp
from week15.src.day3.batching_and_fairness import (
    simulate_rolling_horizon_and_cancellations,
    run_fairness_and_constraints_tradeoff,
)


def run_day3() -> dict:
    print("=" * 70)
    print("WEEK 15 DAY 3: ROUTE OPTIMIZATION WITH GOOGLE OR-TOOLS")
    print("=" * 70)

    inst = generate_vrp_instance(n_orders=36, n_riders=2)

    # 1. Baselines
    r_rider = evaluate_routes(solve_rider_chosen_baseline(inst), inst)
    r_nn = evaluate_routes(solve_nearest_neighbour(inst), inst)
    r_2opt = evaluate_routes(solve_two_opt(inst), inst)

    # 2. OR-Tools VRP (GLS vs Tabu + Pickup-Delivery demo pair (2 -> 10))
    or_gls = solve_ortools_vrp(inst, search_strategy="GUIDED_LOCAL_SEARCH", pickup_delivery_pairs=[(2, 10)], time_limit_sec=3)
    r_or_gls = evaluate_routes(or_gls["routes"], inst)

    or_tabu = solve_ortools_vrp(inst, search_strategy="TABU_SEARCH", time_limit_sec=3)
    r_or_tabu = evaluate_routes(or_tabu["routes"], inst)

    km_reduction_vs_rider_pct = round((1.0 - r_or_gls["total_km"] / max(0.1, r_rider["total_km"])) * 100, 2)
    km_reduction_vs_nn_pct = round((1.0 - r_or_gls["total_km"] / max(0.1, r_nn["total_km"])) * 100, 2)

    comparison = [
        {"method": "Baseline 1: Rider-Chosen Order", **r_rider},
        {"method": "Baseline 2: Nearest Neighbour", **r_nn},
        {"method": "Baseline 3: 2-Opt Local Search", **r_2opt},
        {"method": "OR-Tools VRP (Guided Local Search + PDP)", **r_or_gls},
        {"method": "OR-Tools VRP (Tabu Search)", **r_or_tabu},
    ]

    print("[1/3] Routing Baselines vs OR-Tools:")
    for row in comparison:
        print(f"  - {row['method']:42s} | KM={row['total_km']:6.2f} | Time={row['total_fleet_time_min']:6.1f}m | On-Time={row['on_time_pct']}%")
    print(f"      Distance Savings: -{km_reduction_vs_rider_pct}% vs Rider-Chosen | -{km_reduction_vs_nn_pct}% vs Nearest Neighbour (Target >=15% met={km_reduction_vs_rider_pct >= 15.0})")

    # 3. Rolling Horizon & Batching
    roll_res = simulate_rolling_horizon_and_cancellations(inst)
    print(f"[2/3] Rolling Batching & Re-Opt: Directional batches={roll_res['directional_batches_sizes']} | Cancelled handled={roll_res['cancelled_orders_handled']} | Stability={roll_res['rider_route_stability_pct']}%.")

    # 4. Fairness & Trade-off
    fair_res = run_fairness_and_constraints_tradeoff(inst)
    print(f"[3/3] Fairness & Prayer Breaks Trade-Off chart -> {fair_res['tradeoff_chart']}")

    out = {
        "comparison": comparison,
        "km_reduction_vs_rider_chosen_pct": km_reduction_vs_rider_pct,
        "km_reduction_vs_nearest_neighbour_pct": km_reduction_vs_nn_pct,
        "target_15_pct_met": km_reduction_vs_rider_pct >= 15.0,
        "rolling_horizon": roll_res,
        "fairness_tradeoff": fair_res,
    }
    with open(RESULTS_DIR / "day3_vrp_results.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    _write_day3_report(out)
    return out


def _write_day3_report(out: dict):
    lines = [
        "# Week 15 Day 3: OR-Tools Route Optimization & Trade-Off Report",
        "",
        "## 1. Baseline vs Google OR-Tools Comparison (36 Parcels, 2 Riders, 25 kg Limit, Before-1PM Windows)",
        "",
        "| Method | Total KM | Total Time (min) | On-Time SLA % |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for row in out["comparison"]:
        lines.append(f"| **{row['method']}** | `{row['total_km']}` | `{row['total_fleet_time_min']}` | `{row['on_time_pct']}%` |")
    lines.extend([
        "",
        f"- **KM Reduction vs Rider-Chosen**: **`-{out['km_reduction_vs_rider_chosen_pct']}%`** (Target >= 15% met: `{out['target_15_pct_met']}`)",
        f"- **KM Reduction vs Nearest Neighbour**: **`-{out['km_reduction_vs_nearest_neighbour_pct']}%`**",
        "",
        "## 2. Rolling-Horizon Batching & Fairness Trade-Off",
        f"- **Directional Batches**: `{out['rolling_horizon']['directional_batches_sizes']}` | **Route Stability**: `{out['rolling_horizon']['rider_route_stability_pct']}%`",
        "",
        "| Operational Policy | Total KM | On-Time % | Jain's Fairness | Prayer Break |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for p in out["fairness_tradeoff"]["policies"]:
        lines.append(f"| {p['policy']} | `{p['total_km']}` | `{p['on_time_pct']}%` | `{p['jains_fairness_index']}` | `{p['prayer_break_included']}` |")

    with open(DOCS_DIR / "day3_vrp_comparison_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run_day3()
