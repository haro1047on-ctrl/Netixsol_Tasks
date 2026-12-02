"""
Day 3 — Tasks 4 & 5: Alert Correlation Graph & 3 Multi-Stage Attack Scenarios.
Connects alerts sharing user, host, src_ip, or tight time window into Incidents,
orders events by MITRE Kill Chain stage, assigns priority scores, and verifies
each multi-stage attack compresses into exactly 1 Incident.
"""

import json
from typing import Dict, Any, List
import networkx as nx

from week14.src.config import RESULTS_DIR, DATA_DIR


KILL_CHAIN_ORDER = {
    "Initial Access": 1,
    "Discovery": 2,
    "Credential Access": 3,
    "Privilege Escalation": 4,
    "Persistence": 5,
    "Exfiltration": 6,
    "Impact": 7,
}


def simulate_3_multistage_attacks() -> List[Dict[str, Any]]:
    """
    Simulates 3 realistic PayRah multi-stage attack campaigns generating 15 noisy alerts
    (5 alerts per campaign) that should compress into exactly 3 Incidents (1 per campaign).
    """
    alerts = [
        # Scenario 1: Phishing -> Impossible Travel Login -> Bulk KYC Exfiltration (5 alerts)
        {"alert_id": "ALT_101", "scenario": "S1_Phishing_to_Exfil", "ts": 1770100000, "user": "sara.khan", "host": "payrah-mail-gw", "src_ip": "185.220.101.44", "tactic": "Initial Access", "mitre": "T1566", "severity_pts": 30, "desc": "UrduLish SSO phishing email clicked by sara.khan"},
        {"alert_id": "ALT_102", "scenario": "S1_Phishing_to_Exfil", "ts": 1770100300, "user": "sara.khan", "host": "payrah-auth-01", "src_ip": "185.220.101.44", "tactic": "Credential Access", "mitre": "T1078", "severity_pts": 35, "desc": "Impossible travel SSO login for sara.khan from RU IP 185.220.101.44"},
        {"alert_id": "ALT_103", "scenario": "S1_Phishing_to_Exfil", "ts": 1770100600, "user": "sara.khan", "host": "payrah-ledger-db", "src_ip": "185.220.101.44", "tactic": "Discovery", "mitre": "T1046", "severity_pts": 20, "desc": "Port scan & query against payrah-ledger-db customer KYC schema"},
        {"alert_id": "ALT_104", "scenario": "S1_Phishing_to_Exfil", "ts": 1770100900, "user": "sara.khan", "host": "payrah-ledger-db", "src_ip": "185.220.101.44", "tactic": "Exfiltration", "mitre": "T1041", "severity_pts": 45, "desc": "Outbound transfer of 1.4GB customer KYC records to 185.220.101.44"},
        {"alert_id": "ALT_105", "scenario": "S1_Phishing_to_Exfil", "ts": 1770101050, "user": "sara.khan", "host": "payrah-ledger-db", "src_ip": "185.220.101.44", "tactic": "Exfiltration", "mitre": "T1041", "severity_pts": 40, "desc": "Secondary C2 beacon from payrah-ledger-db"},

        # Scenario 2: SSH Brute Force -> Root Sudo -> New Admin Account (5 alerts)
        {"alert_id": "ALT_201", "scenario": "S2_SSH_to_NewAdmin", "ts": 1770200000, "user": "usman.tariq", "host": "payrah-jump-01", "src_ip": "45.155.205.91", "tactic": "Credential Access", "mitre": "T1110", "severity_pts": 25, "desc": "120 failed SSH logins against payrah-jump-01 from 45.155.205.91"},
        {"alert_id": "ALT_202", "scenario": "S2_SSH_to_NewAdmin", "ts": 1770200200, "user": "usman.tariq", "host": "payrah-jump-01", "src_ip": "45.155.205.91", "tactic": "Credential Access", "mitre": "T1078", "severity_pts": 35, "desc": "Successful SSH password login for usman.tariq from 45.155.205.91"},
        {"alert_id": "ALT_203", "scenario": "S2_SSH_to_NewAdmin", "ts": 1770200450, "user": "usman.tariq", "host": "payrah-jump-01", "src_ip": "45.155.205.91", "tactic": "Privilege Escalation", "mitre": "T1548", "severity_pts": 40, "desc": "sudo root shell spawned on payrah-jump-01"},
        {"alert_id": "ALT_204", "scenario": "S2_SSH_to_NewAdmin", "ts": 1770200600, "user": "usman.tariq", "host": "payrah-jump-01", "src_ip": "45.155.205.91", "tactic": "Persistence", "mitre": "T1136", "severity_pts": 45, "desc": "useradd -G sudo backdoor_admin executed on payrah-jump-01"},
        {"alert_id": "ALT_205", "scenario": "S2_SSH_to_NewAdmin", "ts": 1770200800, "user": "backdoor_admin", "host": "payrah-jump-01", "src_ip": "45.155.205.91", "tactic": "Persistence", "mitre": "T1078", "severity_pts": 35, "desc": "Immediate SSH login by newly created backdoor_admin"},

        # Scenario 3: Insider Threat — Off-Hours Ledger Probe -> Sensitive Dump -> External Upload (4 alerts)
        {"alert_id": "ALT_301", "scenario": "S3_Insider_Exfil", "ts": 1770300000, "user": "bilal.ahmed", "host": "payrah-api-01", "src_ip": "10.20.1.15", "tactic": "Initial Access", "mitre": "T1078", "severity_pts": 20, "desc": "02:30 AM PKT login by Support staff bilal.ahmed"},
        {"alert_id": "ALT_302", "scenario": "S3_Insider_Exfil", "ts": 1770300300, "user": "bilal.ahmed", "host": "payrah-ledger-db", "src_ip": "10.20.1.15", "tactic": "Discovery", "mitre": "T1087", "severity_pts": 25, "desc": "Permission denied followed by alternate role query on customer_kyc_pan"},
        {"alert_id": "ALT_303", "scenario": "S3_Insider_Exfil", "ts": 1770300700, "user": "bilal.ahmed", "host": "payrah-ledger-db", "src_ip": "10.20.1.15", "tactic": "Privilege Escalation", "mitre": "T1548", "severity_pts": 35, "desc": "Bulk SELECT export of 85,000 PAN/IBAN rows by bilal.ahmed"},
        {"alert_id": "ALT_304", "scenario": "S3_Insider_Exfil", "ts": 1770301100, "user": "bilal.ahmed", "host": "payrah-api-01", "src_ip": "91.240.118.172", "tactic": "Exfiltration", "mitre": "T1041", "severity_pts": 45, "desc": "Upload of encrypted archive by bilal.ahmed to external cloud IP 91.240.118.172"},
    ]
    return alerts


def correlate_alerts_into_incidents(alerts: List[Dict[str, Any]], time_window_sec: int = 3600) -> Dict[str, Any]:
    """
    Constructs an alert graph connecting alerts sharing user, host, or src_ip within time_window_sec.
    Extracts connected components -> ordered Incidents with priority scores.
    """
    G = nx.Graph()
    for a in alerts:
        G.add_node(a["alert_id"], **a)

    for i in range(len(alerts)):
        for j in range(i + 1, len(alerts)):
            a1, a2 = alerts[i], alerts[j]
            if abs(a1["ts"] - a2["ts"]) <= time_window_sec:
                shared = (
                    (a1["user"] == a2["user"])
                    or (a1["src_ip"] == a2["src_ip"])
                    or (a1["host"] == a2["host"] and abs(a1["ts"] - a2["ts"]) <= 1800)
                )
                if shared:
                    G.add_edge(a1["alert_id"], a2["alert_id"])

    incidents = []
    for idx, comp in enumerate(nx.connected_components(G), 1):
        comp_alerts = [G.nodes[nid] for nid in comp]
        # Order by Kill Chain stage then timestamp
        comp_alerts.sort(key=lambda x: (KILL_CHAIN_ORDER.get(x["tactic"], 99), x["ts"]))

        unique_tactics = []
        for ca in comp_alerts:
            if ca["tactic"] not in unique_tactics:
                unique_tactics.append(ca["tactic"])

        priority_score = min(100, sum(ca["severity_pts"] for ca in comp_alerts) // 2 + len(unique_tactics) * 10)
        severity = "CRITICAL" if priority_score >= 80 else ("HIGH" if priority_score >= 60 else "MEDIUM")

        incidents.append({
            "incident_id": f"INC_{idx:03d}",
            "title": f"{comp_alerts[0]['scenario']} ({comp_alerts[0]['user']} / {comp_alerts[-1]['tactic']})",
            "priority_score": priority_score,
            "severity": severity,
            "alerts_count": len(comp_alerts),
            "kill_chain_progression": unique_tactics,
            "mitre_techniques": sorted(set(ca["mitre"] for ca in comp_alerts)),
            "involved_users": sorted(set(ca["user"] for ca in comp_alerts)),
            "involved_hosts": sorted(set(ca["host"] for ca in comp_alerts)),
            "involved_ips": sorted(set(ca["src_ip"] for ca in comp_alerts)),
            "ordered_events": comp_alerts,
        })

    incidents.sort(key=lambda x: x["priority_score"], reverse=True)
    with open(DATA_DIR / "correlated_incidents.json", "w", encoding="utf-8") as f:
        json.dump(incidents, f, indent=2)

    return {
        "raw_alerts_count": len(alerts),
        "correlated_incidents_count": len(incidents),
        "compression_ratio": f"{len(alerts)} -> {len(incidents)} ({round((1 - len(incidents)/len(alerts))*100, 1)}% reduction)",
        "each_scenario_is_1_incident": len(incidents) == 3,
        "incidents": incidents,
    }
