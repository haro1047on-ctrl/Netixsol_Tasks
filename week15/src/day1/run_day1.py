"""
Day 1 Master Runner: Road Network -> Data Gen -> H3 Indexing -> Address Intelligence (200) -> EDA.
"""

import json
import duckdb
from week15.src.config import DUCKDB_GIS_PATH, RESULTS_DIR
from week15.src.day1.road_network import compare_straight_vs_road, LAHORE_HUBS
from week15.src.day1.address_intelligence import evaluate_200_addresses
from week15.src.day1.data_generator import generate_60_days_data
from week15.src.day1.h3_indexing import aggregate_h3_heatmaps
from week15.src.day1.geospatial_eda import run_geospatial_eda


def run_day1() -> dict:
    print("=" * 70)
    print("WEEK 15 DAY 1: RAFTAREXPRESS LAHORE GEOSPATIAL FOUNDATION")
    print("=" * 70)

    road_res = compare_straight_vs_road()
    print(f"[1/5] Road Network: Mean road/straight circuity = {road_res['mean_circuity_ratio']}x across {road_res['pairs_evaluated']} Lahore pairs.")

    addr_res = evaluate_200_addresses()
    print(
        f"[2/5] Address Intelligence (200 labelled): Baseline <=100m = {addr_res['baseline_area_geocoder']['within_100m_pct']}% -> "
        f"Pipeline <=100m = {addr_res['address_intelligence_pipeline']['within_100m_pct']}%."
    )

    gen_res = generate_60_days_data(n_orders=12000, n_riders=800)
    print(f"[3/5] Generated 60-day dataset: {gen_res['orders_generated']} orders, {gen_res['riders_generated']} riders in DuckDB/PostGIS schema.")

    con = duckdb.connect(str(DUCKDB_GIS_PATH), read_only=True)
    orders_df = con.execute("SELECT * FROM orders").df()
    riders_df = con.execute("SELECT * FROM riders").df()
    con.close()

    h3_res = aggregate_h3_heatmaps(orders_df, riders_df, LAHORE_HUBS)
    print(f"[4/5] H3 Res-{h3_res['h3_resolution']} Indexing: {h3_res['active_order_hexagons']} active hexes -> {h3_res['folium_map_path']}.")

    eda_res = run_geospatial_eda()
    print(f"[5/5] Geospatial EDA & Notebook complete (Late={eda_res['overall_late_pct']}%, COD Refusal={eda_res['overall_cod_refusal_pct']}%).")

    out = {"road": road_res, "address": addr_res, "data_gen": gen_res, "h3": h3_res, "eda": eda_res}
    with open(RESULTS_DIR / "day1_summary.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return out


if __name__ == "__main__":
    run_day1()
