"""
Day 3 — Task 2: VRP Routing Baselines (Rider-Chosen Order, Nearest Neighbour, 2-Opt).
Benchmarks total km, total time, and on-time SLA % on Lahore multi-stop parcels.
"""

from typing import Dict, Any, List, Tuple
import numpy as np

from week15.src.config import RANDOM_SEED
from week15.src.day1.road_network import LahoreRoutingEngine, LAHORE_HUBS


def generate_vrp_instance(n_orders: int = 36, n_riders: int = 2, seed: int = RANDOM_SEED) -> Dict[str, Any]:
    """
    Creates a realistic Lahore dispatch batch:
    - Depot at Gulberg Hub (index 0)
    - 36 parcels (~18 parcels per rider), ~25 kg bike capacity per rider
    - Priority express customers who MUST be served before 1:00 PM (within 60 mins from 12:00 PM dispatch)
    """
    rng = np.random.default_rng(seed)
    hub = LAHORE_HUBS[0]
    routing = LahoreRoutingEngine(try_live_osmnx=False)

    stops = [{
        "stop_id": "DEPOT",
        "lat": hub["lat"],
        "lon": hub["lon"],
        "weight_kg": 0.0,
        "tw_start_min": 0,
        "tw_end_min": 240,
        "service_min": 0,
        "is_express": False,
        "cod_high_risk": False,
    }]

    for i in range(1, n_orders + 1):
        lat = hub["lat"] + float(rng.uniform(-0.045, 0.045))
        lon = hub["lon"] + float(rng.uniform(-0.045, 0.045))
        is_exp = (i <= 6)  # 6 priority before-1pm customers (~3 per rider)
        weight = round(float(rng.uniform(0.6, 1.8)), 2)
        cod_risk = bool(i % 7 == 0)
        stops.append({
            "stop_id": f"P_{i:02d}",
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "weight_kg": weight,
            "tw_start_min": 0,
            "tw_end_min": 65 if is_exp else 210,
            "service_min": 5 if cod_risk else 3,  # Extra confirmation time on high-risk COD
            "is_express": is_exp,
            "cod_high_risk": cod_risk,
        })

    pts = [(s["lat"], s["lon"]) for s in stops]
    dist_mat, time_mat = routing.travel_time_matrix(pts)
    return {
        "n_orders": n_orders,
        "n_riders": n_riders,
        "capacity_kg": 25.0,
        "stops": stops,
        "dist_mat": dist_mat,
        "time_mat": time_mat,
    }


def evaluate_routes(routes: List[List[int]], inst: Dict[str, Any]) -> Dict[str, Any]:
    dist_mat = inst["dist_mat"]
    time_mat = inst["time_mat"]
    stops = inst["stops"]

    total_km = 0.0
    max_rider_time = 0.0
    total_time = 0.0
    on_time = 0
    total_served = 0
    rider_kms = []

    for r in routes:
        cur = 0
        t = 0.0
        r_km = 0.0
        for nxt in r:
            r_km += float(dist_mat[cur, nxt])
            t += float(time_mat[cur, nxt])
            total_served += 1
            if t <= stops[nxt]["tw_end_min"]:
                on_time += 1
            t += stops[nxt]["service_min"]
            cur = nxt
        # Return to hub
        r_km += float(dist_mat[cur, 0])
        t += float(time_mat[cur, 0])
        total_km += r_km
        total_time += t
        max_rider_time = max(max_rider_time, t)
        rider_kms.append(round(r_km, 2))

    return {
        "total_km": round(total_km, 2),
        "total_fleet_time_min": round(total_time, 1),
        "makespan_min": round(max_rider_time, 1),
        "on_time_pct": round(on_time / max(1, total_served) * 100, 2),
        "rider_kms": rider_kms,
    }


def solve_rider_chosen_baseline(inst: Dict[str, Any]) -> List[List[int]]:
    """Simulates human rider delivering sequentially by order-ID/zone without route optimization."""
    n_riders = inst["n_riders"]
    n_orders = inst["n_orders"]
    # Interleave orders across riders respecting 25kg limit
    routes: List[List[int]] = [[] for _ in range(n_riders)]
    loads = [0.0] * n_riders
    # Slight random/FIFO inefficiency typical of rider manual bag sorting
    order_ids = list(range(1, n_orders + 1))
    # Sort alternating far/near (manual FIFO mismatch)
    for idx, oid in enumerate(order_ids):
        r_i = idx % n_riders
        w = inst["stops"][oid]["weight_kg"]
        if loads[r_i] + w > inst["capacity_kg"]:
            r_i = (r_i + 1) % n_riders
        routes[r_i].append(oid)
        loads[r_i] += w
    return routes


def solve_nearest_neighbour(inst: Dict[str, Any]) -> List[List[int]]:
    n_riders = inst["n_riders"]
    unvisited = set(range(1, inst["n_orders"] + 1))
    dist_mat = inst["dist_mat"]
    stops = inst["stops"]
    routes: List[List[int]] = []

    for _ in range(n_riders):
        route = []
        cur = 0
        load = 0.0
        while unvisited:
            feasible = [u for u in unvisited if load + stops[u]["weight_kg"] <= inst["capacity_kg"]]
            if not feasible:
                break
            nxt = min(feasible, key=lambda u: dist_mat[cur, u])
            route.append(nxt)
            load += stops[nxt]["weight_kg"]
            unvisited.remove(nxt)
            cur = nxt
        routes.append(route)
    # Assign any leftover safely
    for u in unvisited:
        routes[-1].append(u)
    return routes


def _route_dist(r: List[int], dist_mat: np.ndarray) -> float:
    if not r:
        return 0.0
    d = dist_mat[0, r[0]] + dist_mat[r[-1], 0]
    for i in range(len(r) - 1):
        d += dist_mat[r[i], r[i + 1]]
    return float(d)


def solve_two_opt(inst: Dict[str, Any]) -> List[List[int]]:
    routes = solve_nearest_neighbour(inst)
    dist_mat = inst["dist_mat"]
    improved_routes = []
    for r in routes:
        best = list(r)
        best_d = _route_dist(best, dist_mat)
        improved = True
        while improved:
            improved = False
            for i in range(len(best) - 1):
                for j in range(i + 2, len(best)):
                    cand = best[:i] + best[i:j][::-1] + best[j:]
                    cand_d = _route_dist(cand, dist_mat)
                    if cand_d + 1e-6 < best_d:
                        best, best_d, improved = cand, cand_d, True
        improved_routes.append(best)
    return improved_routes
