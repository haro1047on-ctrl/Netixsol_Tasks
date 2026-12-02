"""
Day 1 — Task 2: H3 Hexagonal Spatial Indexing & Heatmaps.
Converts hubs, orders, and riders to H3 Resolution 8 hexagons (justified for motorbike dispatch),
aggregates spatial demand/supply heatmaps, and renders an interactive Folium map.
"""

import json
from typing import Dict, Any, List
import h3
import folium
import pandas as pd

from week15.src.config import H3_RESOLUTION, EDA_DIR, RESULTS_DIR, LAHORE_CENTER


def latlon_to_h3(lat: float, lon: float, res: int = H3_RESOLUTION) -> str:
    if hasattr(h3, "latlng_to_cell"):
        return h3.latlng_to_cell(lat, lon, res)
    return h3.geo_to_h3(lat, lon, res)


def h3_to_boundary(cell: str) -> List[List[float]]:
    if hasattr(h3, "cell_to_boundary"):
        return [[lat, lon] for lat, lon in h3.cell_to_boundary(cell)]
    return [[lat, lon] for lat, lon in h3.h3_to_geo_boundary(cell)]


def h3_to_center(cell: str) -> tuple[float, float]:
    if hasattr(h3, "cell_to_latlng"):
        return h3.cell_to_latlng(cell)
    return h3.h3_to_geo(cell)


def aggregate_h3_heatmaps(orders_df: pd.DataFrame, riders_df: pd.DataFrame, hubs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Aggregates order demand, late rates, COD refusal rates, and rider supply per H3 Resolution 8 hex.
    Justification: Res 8 (~0.737 km^2, ~461m edge) matches a 3-5 minute motorbike micro-zone in Lahore;
    Res 7 (5.16 km^2) merges distinct neighborhoods across the Canal, while Res 9 (0.105 km^2) fragments sparse demand.
    """
    hex_stats = (
        orders_df.groupby("dropoff_h3_res8")
        .agg(
            order_count=("order_id", "count"),
            avg_delivery_min=("delivery_time_min", "mean"),
            late_rate=("is_late", "mean"),
            cod_refusal_rate=("cod_refused", "mean"),
        )
        .reset_index()
        .rename(columns={"dropoff_h3_res8": "h3_index"})
    )

    rider_counts = riders_df.groupby("h3_res8")["rider_id"].count().to_dict()
    hex_stats["rider_count"] = hex_stats["h3_index"].map(lambda h: int(rider_counts.get(h, 0)))

    # Build interactive Folium H3 Heatmap
    m = folium.Map(location=list(LAHORE_CENTER), zoom_start=12, tiles="CartoDB positron")
    max_cnt = max(1, int(hex_stats["order_count"].max()))

    for _, row in hex_stats.iterrows():
        boundary = h3_to_boundary(row["h3_index"])
        intensity = row["order_count"] / max_cnt
        color = "#dc2626" if intensity > 0.65 else ("#f59e0b" if intensity > 0.30 else "#0284c7")
        folium.Polygon(
            locations=boundary,
            color=color,
            weight=1.5,
            fill=True,
            fill_color=color,
            fill_opacity=0.45,
            tooltip=f"H3 {row['h3_index']} | Orders: {row['order_count']} | Riders: {row['rider_count']} | Late: {row['late_rate']*100:.1f}%",
        ).add_to(m)

    for hub in hubs:
        folium.Marker(
            location=[hub["lat"], hub["lon"]],
            popup=f"{hub['name']} ({hub['area']})",
            icon=folium.Icon(color="green", icon="home"),
        ).add_to(m)

    map_path = EDA_DIR / "lahore_h3_heatmap.html"
    m.save(str(map_path))

    summary = {
        "h3_resolution": H3_RESOLUTION,
        "resolution_justification": "H3 Resolution 8 (~0.737 km^2, ~461m edge) matches 3-5 min Lahore motorbike courier micro-zones without over-fragmenting demand.",
        "active_order_hexagons": int(len(hex_stats)),
        "top_5_demand_hexagons": hex_stats.sort_values("order_count", ascending=False).head(5).to_dict(orient="records"),
        "folium_map_path": str(map_path),
    }
    with open(RESULTS_DIR / "day1_h3_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary
