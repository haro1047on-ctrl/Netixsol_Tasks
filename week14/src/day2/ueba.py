"""
Day 2 — Task 4: UEBA (User & Entity Behavior Analytics).
Learns per-user baselines (country, hour, hosts) and flags impossible travel, brute force,
unusual database/sudo access, computing an exponentially decaying risk score.
"""

import json
import math
from typing import Dict, Any, List
import pandas as pd

from week14.src.config import DUCKDB_SIEM_PATH, RESULTS_DIR
import duckdb


class UEBAEngine:
    """
    Tracks per-user behavioral profiles and updates exponentially decaying risk scores:
    R_t = R_{t-1} * exp(-lambda * delta_hours) + anomaly_weight
    """

    def __init__(self, half_life_hours: float = 12.0):
        self.decay_lambda = math.log(2.0) / half_life_hours
        self.user_profiles: Dict[str, Dict[str, Any]] = {}

    def fit_baselines(self, df_events: pd.DataFrame) -> None:
        benign = df_events[df_events["is_attack"] == 0]
        for user, grp in benign.groupby("user_name"):
            if user == "system":
                continue
            self.user_profiles[user] = {
                "home_countries": set(grp["source_geo_country"].unique()),
                "normal_hosts": set(grp["host_name"].unique()),
                "active_hours": (int(grp["hour"].min()), int(grp["hour"].max())),
            }

    def score_sequence(self, user_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        risk_by_user: Dict[str, float] = {}
        last_seen: Dict[str, Dict[str, Any]] = {}
        fail_streaks: Dict[str, int] = {}
        flagged_events = []

        for ev in sorted(user_events, key=lambda x: x["epoch"]):
            user = ev.get("user_name", "system")
            if user == "system":
                continue
            prof = self.user_profiles.get(user, {"home_countries": {"PK"}, "normal_hosts": set(), "active_hours": (0, 23)})

            prev_r = risk_by_user.get(user, 0.0)
            prev_ev = last_seen.get(user)
            dt_hours = max(0.0, (ev["epoch"] - prev_ev["epoch"]) / 3600.0) if prev_ev else 0.0
            decayed_r = prev_r * math.exp(-self.decay_lambda * dt_hours)

            triggers = []
            weight = 0.0

            # 1. Impossible travel (country changed within < 2 hours)
            if prev_ev and ev["source_geo_country"] != prev_ev["source_geo_country"] and dt_hours < 2.0:
                triggers.append(f"Impossible Travel ({prev_ev['source_geo_country']} -> {ev['source_geo_country']} in {dt_hours*60:.0f} mins)")
                weight += 42.0

            # 2. Brute force streak (>= 3 failures)
            if ev.get("event_outcome") == "failure":
                fail_streaks[user] = fail_streaks.get(user, 0) + 1
                if fail_streaks[user] >= 3:
                    triggers.append(f"Brute Force Streak ({fail_streaks[user]} consecutive auth failures)")
                    weight += 28.0
            else:
                fail_streaks[user] = 0

            # 3. Unusual foreign country or critical ledger host access
            if ev["source_geo_country"] not in prof["home_countries"]:
                triggers.append(f"Unusual Geo Country ({ev['source_geo_country']})")
                weight += 20.0

            if "ledger" in ev.get("host_name", "") and "permission denied" in ev.get("message", "").lower():
                triggers.append("Unauthorized Ledger DB Table Probe")
                weight += 35.0

            new_r = round(min(100.0, decayed_r + weight), 2)
            risk_by_user[user] = new_r
            last_seen[user] = ev

            if triggers:
                flagged_events.append({
                    "user": user,
                    "epoch": ev["epoch"],
                    "host": ev.get("host_name"),
                    "country": ev["source_geo_country"],
                    "triggers": triggers,
                    "risk_score_0_100": new_r,
                })

        return flagged_events


def run_ueba_demo() -> Dict[str, Any]:
    con = duckdb.connect(str(DUCKDB_SIEM_PATH), read_only=True)
    df = con.execute("SELECT * FROM ecs_events ORDER BY epoch LIMIT 2500").df()
    con.close()

    ueba = UEBAEngine(half_life_hours=12.0)
    ueba.fit_baselines(df)

    # Synthetic multi-signal UEBA demo events for Ali & Sara
    demo_stream = [
        {"user_name": "ali.raza", "epoch": 1770050000, "hour": 10, "source_geo_country": "PK", "host_name": "payrah-auth-01", "event_outcome": "success", "message": "Normal login from Karachi"},
        {"user_name": "ali.raza", "epoch": 1770050900, "hour": 10, "source_geo_country": "RU", "host_name": "payrah-auth-01", "event_outcome": "failure", "message": "Failed login"},
        {"user_name": "ali.raza", "epoch": 1770050960, "hour": 10, "source_geo_country": "RU", "host_name": "payrah-auth-01", "event_outcome": "failure", "message": "Failed login"},
        {"user_name": "ali.raza", "epoch": 1770051020, "hour": 10, "source_geo_country": "RU", "host_name": "payrah-auth-01", "event_outcome": "failure", "message": "Failed login"},
        {"user_name": "ali.raza", "epoch": 1770051300, "hour": 10, "source_geo_country": "RU", "host_name": "payrah-ledger-db", "event_outcome": "failure", "message": "ERROR: permission denied for table customer_kyc_pan"},
    ]
    demo_alerts = ueba.score_sequence(demo_stream)
    cohort_alerts = ueba.score_sequence(df.to_dict(orient="records"))

    report = {
        "users_baselined": len(ueba.user_profiles),
        "cohort_ueba_alerts": len(cohort_alerts),
        "demo_sequence_alerts": demo_alerts,
    }
    with open(RESULTS_DIR / "day2_ueba_demo.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
