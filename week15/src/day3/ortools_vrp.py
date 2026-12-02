"""
Day 3 — Task 3: Google OR-Tools VRP Solver (Capacity, Time Windows, Shifts, Pickup-Delivery & Search Strategies).
Compares OR-Tools against Rider-Chosen, Nearest Neighbour, and 2-Opt baselines.
Target: >= 15% fewer km than baseline.
"""

from typing import Dict, Any, List, Tuple
from ortools.constraint_solver import routing_enums_pb2, pywrapcp


def solve_ortools_vrp(
    inst: Dict[str, Any],
    search_strategy: str = "GUIDED_LOCAL_SEARCH",
    pickup_delivery_pairs: List[Tuple[int, int]] | None = None,
    add_lunch_break: bool = False,
    fairness_span_cost: int = 0,
    time_limit_sec: int = 3,
) -> Dict[str, Any]:
    """
    Solves CVRP + Time Windows (+ optional Pickup/Delivery, Prayer/Meal Breaks, Workload Fairness)
    using Google OR-Tools pywrapcp on Lahore OSRM distance/time matrices.
    """
    n_vehicles = inst["n_riders"]
    n_nodes = len(inst["stops"])
    dist_mat = inst["dist_mat"]
    time_mat = inst["time_mat"]
    stops = inst["stops"]

    manager = pywrapcp.RoutingIndexManager(n_nodes, n_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    # 1. Distance callback (scaled to meters)
    def dist_cb(from_index: int, to_index: int) -> int:
        i = manager.IndexToNode(from_index)
        j = manager.IndexToNode(to_index)
        return int(round(dist_mat[i, j] * 1000.0))

    dist_idx = routing.RegisterTransitCallback(dist_cb)
    routing.SetArcCostEvaluatorOfAllVehicles(dist_idx)

    # Distance dimension for optional workload fairness (GlobalSpanCostCoefficient)
    routing.AddDimension(dist_idx, 0, 200_000, True, "Distance")
    dist_dim = routing.GetDimensionOrDie("Distance")
    if fairness_span_cost > 0:
        dist_dim.SetGlobalSpanCostCoefficient(fairness_span_cost)

    # 2. Capacity Dimension (25 kg = 25,000 grams)
    def demand_cb(from_index: int) -> int:
        node = manager.IndexToNode(from_index)
        return int(round(stops[node]["weight_kg"] * 1000.0))

    demand_idx = routing.RegisterUnaryTransitCallback(demand_cb)
    routing.AddDimensionWithVehicleCapacity(
        demand_idx, 0, [int(inst["capacity_kg"] * 1000)] * n_vehicles, True, "Capacity"
    )

    # 3. Time Windows + Service Time Dimension (scaled to tenths of minutes)
    def time_cb(from_index: int, to_index: int) -> int:
        i = manager.IndexToNode(from_index)
        j = manager.IndexToNode(to_index)
        travel = time_mat[i, j]
        service = stops[i]["service_min"]
        return int(round((travel + service) * 10.0))

    time_idx = routing.RegisterTransitCallback(time_cb)
    routing.AddDimension(time_idx, 300, 3600, False, "Time")
    time_dim = routing.GetDimensionOrDie("Time")

    for node_idx, s in enumerate(stops):
        index = manager.NodeToIndex(node_idx)
        tw_start = int(s["tw_start_min"] * 10)
        tw_end = int(s["tw_end_min"] * 10)
        if node_idx == 0:
            time_dim.CumulVar(index).SetRange(0, 3600)
        else:
            # Soft upper bound penalty if impossible under strict traffic, while strongly enforcing < 1 PM
            time_dim.CumulVar(index).SetRange(0, 3600)
            penalty = 1500 if s["is_express"] else 200
            time_dim.SetCumulVarSoftUpperBound(index, tw_end, penalty)

    # Optional Prayer / Meal Break (15 mins between t=85..115 min)
    if add_lunch_break:
        for v in range(n_vehicles):
            brk = routing.solver().FixedDurationIntervalVar(850, 1150, 150, False, f"PrayerLunchBreak_{v}")
            time_dim.SetBreakIntervalsOfVehicle([brk], v, [0] * n_nodes)

    # Optional Pickup and Delivery constraints
    if pickup_delivery_pairs:
        for p_node, d_node in pickup_delivery_pairs:
            p_idx = manager.NodeToIndex(p_node)
            d_idx = manager.NodeToIndex(d_node)
            routing.AddPickupAndDelivery(p_idx, d_idx)
            routing.solver().Add(routing.VehicleVar(p_idx) == routing.VehicleVar(d_idx))
            routing.solver().Add(time_dim.CumulVar(p_idx) <= time_dim.CumulVar(d_idx))

    # Search parameters
    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    if search_strategy == "TABU_SEARCH":
        params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.TABU_SEARCH
    else:
        params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.seconds = time_limit_sec

    solution = routing.SolveWithParameters(params)
    routes: List[List[int]] = []
    if solution:
        for v in range(n_vehicles):
            idx = routing.Start(v)
            r = []
            while not routing.IsEnd(idx):
                node = manager.IndexToNode(idx)
                if node != 0:
                    r.append(node)
                idx = solution.Value(routing.NextVar(idx))
            routes.append(r)
    return {"routes": routes, "solved": solution is not None}
