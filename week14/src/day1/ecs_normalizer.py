"""
Day 1 — Task 4: ECS/OCSF Normalization, GeoIP/Asset/User Enrichment, and DuckDB SIEM Storage.
"""

import json
from datetime import datetime, timezone
from typing import Dict, Any, List
import duckdb
import pandas as pd

from week14.src.config import DUCKDB_SIEM_PATH, PROCESSED_DIR


GEOIP_TABLE = {
    "PK": {"country_name": "Pakistan", "lat": 31.52, "lon": 74.35, "threat_tier": "trusted"},
    "RU": {"country_name": "Russia", "lat": 55.75, "lon": 37.61, "threat_tier": "elevated"},
    "KP": {"country_name": "North Korea", "lat": 39.03, "lon": 125.75, "threat_tier": "high_risk"},
    "NL": {"country_name": "Netherlands", "lat": 52.37, "lon": 4.89, "threat_tier": "tor_exit_watch"},
    "CN": {"country_name": "China", "lat": 39.90, "lon": 116.40, "threat_tier": "elevated"},
    "BR": {"country_name": "Brazil", "lat": -23.55, "lon": -46.63, "threat_tier": "watch"},
}

ASSET_CMDB = {
    "payrah-api-01": {"asset_tier": "tier1_payments", "criticality": "high", "env": "prod"},
    "payrah-auth-01": {"asset_tier": "tier0_identity", "criticality": "critical", "env": "prod"},
    "payrah-ledger-db": {"asset_tier": "tier0_core_db", "criticality": "critical", "env": "prod"},
    "payrah-jump-01": {"asset_tier": "tier1_bastion", "criticality": "high", "env": "prod"},
    "payrah-mail-gw": {"asset_tier": "tier2_email", "criticality": "medium", "env": "prod"},
}


def normalize_to_ecs(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Maps heterogeneous telemetry into flat ECS-compliant records enriched with GeoIP & CMDB."""
    ecs_records: List[Dict[str, Any]] = []

    for idx, ev in enumerate(events, 1):
        topic = ev["topic"]
        country = ev.get("country", "PK")
        geo = GEOIP_TABLE.get(country, {"country_name": "Unknown", "lat": 0.0, "lon": 0.0, "threat_tier": "unknown"})
        host = ev.get("host", "payrah-api-01")
        asset = ASSET_CMDB.get(host, {"asset_tier": "standard", "criticality": "medium", "env": "prod"})

        if topic == "payrah.flows":
            cat, action = "network", "network_flow"
            outcome = "failure" if ev["is_attack"] else "success"
            msg = f"Flow {ev['src_ip']} -> {ev['dst_ip']}:{ev['dst_port']} ({ev.get('label')})"
        elif topic == "payrah.syslogs":
            cat, action = "authentication" if "sshd" in ev["raw_log"] else "process", ev.get("regex_rule", "syslog")
            outcome = "failure" if ("Failed" in ev["raw_log"] or "ERROR" in ev["raw_log"]) else "success"
            msg = ev["raw_log"]
        elif topic == "payrah.logins":
            cat, action = "authentication", "user_login"
            outcome = ev.get("outcome", "success")
            msg = f"Login {outcome} for {ev.get('user')} from {ev.get('src_ip')} ({country})"
        else:
            cat, action = "email", "email_received"
            outcome = "failure" if ev.get("spf_dkim") == "fail" else "success"
            msg = f"Email from {ev.get('sender')} subject='{ev.get('subject')}'"

        ts_iso = datetime.fromtimestamp(ev["ts"], tz=timezone.utc).isoformat()
        ecs_records.append({
            "event_id": f"EVT_{idx:06d}",
            "timestamp": ts_iso,
            "epoch": ev["ts"],
            "hour": ev["hour"],
            "event_dataset": topic,
            "event_category": cat,
            "event_action": action,
            "event_outcome": outcome,
            "source_ip": ev.get("src_ip", ""),
            "source_geo_country": country,
            "source_geo_threat_tier": geo["threat_tier"],
            "host_name": host,
            "host_criticality": asset["criticality"],
            "user_name": ev.get("user", "system"),
            "user_department": ev.get("department", "CoreInfra"),
            "template_id": ev.get("template_id", ""),
            "is_attack": int(ev.get("is_attack", 0)),
            "attack_label": ev.get("label", "attack" if ev.get("is_attack") else "benign"),
            "message": msg,
        })

    return ecs_records


def store_in_siem_duckdb(ecs_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    df = pd.DataFrame(ecs_records)
    csv_path = PROCESSED_DIR / "ecs_events.csv"
    df.to_csv(csv_path, index=False)

    con = duckdb.connect(str(DUCKDB_SIEM_PATH))
    con.execute("DROP TABLE IF EXISTS ecs_events")
    con.execute("CREATE TABLE ecs_events AS SELECT * FROM df")
    row_cnt = con.execute("SELECT COUNT(*) FROM ecs_events").fetchone()[0]
    con.close()

    return {"duckdb_path": str(DUCKDB_SIEM_PATH), "ecs_csv": str(csv_path), "rows_stored": int(row_cnt)}
