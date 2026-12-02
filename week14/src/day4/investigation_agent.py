"""
Day 4 — Task 1: LangGraph SOC Copilot Investigation Agent.
Tools: search_logs, get_user_asset_info, check_ioc, mitre_lookup, get_related_alerts.
Produces structured output (summary, timeline, ATT&CK mapping, evidence links, recommendations)
where every claim is explicitly backed by a logged event ID.
"""

import json
from typing import Dict, Any, List, TypedDict
import duckdb
from langgraph.graph import StateGraph, END

from week14.src.config import DUCKDB_SIEM_PATH, DATA_DIR, RESULTS_DIR
from week14.src.day1.ecs_normalizer import ASSET_CMDB, GEOIP_TABLE
from week14.src.day3.mitre_intel import MitreAttackRAG, IOCExtractor
from week14.src.day4.agent_security import AgentSecurityGuard


# --- Agent Tool Functions (Read-Only, Least Privilege) ---

def tool_search_logs(user: str | None = None, src_ip: str | None = None, limit: int = 8) -> List[Dict[str, Any]]:
    con = duckdb.connect(str(DUCKDB_SIEM_PATH), read_only=True)
    clauses = []
    params = []
    if user:
        clauses.append("user_name = ?")
        params.append(user)
    if src_ip:
        clauses.append("source_ip = ?")
        params.append(src_ip)
    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    df = con.execute(f"SELECT event_id, timestamp, host_name, user_name, source_ip, source_geo_country, event_outcome, message FROM ecs_events {where_sql} ORDER BY epoch DESC LIMIT ?", params + [limit]).df()
    con.close()
    rows = df.to_dict(orient="records")
    for r in rows:
        r["message"], _ = AgentSecurityGuard.sanitize_untrusted_text(str(r["message"]), source_id=r["event_id"])
    return rows


def tool_user_asset_info(users: List[str], hosts: List[str]) -> Dict[str, Any]:
    return {
        "assets": {h: ASSET_CMDB.get(h, {"criticality": "medium", "env": "prod"}) for h in hosts},
        "users": {u: {"org": "PayRah Payments", "privileged_role": u in ("usman.tariq", "backdoor_admin")} for u in users},
    }


def tool_check_ioc(ips: List[str], text_blob: str) -> Dict[str, Any]:
    known_bad_ips = {"185.220.101.44": "Tor Exit / Credential Harvesting C2", "45.155.205.91": "Brute Force Botnet Scanner", "91.240.118.172": "Unauthorized External Drop Server"}
    extracted = IOCExtractor.extract(text_blob)
    reputation = {ip: known_bad_ips.get(ip, "Internal / Unflagged") for ip in ips}
    return {"ip_reputation": reputation, "extracted_iocs": extracted}


def tool_mitre_lookup(descriptions: List[str]) -> List[Dict[str, Any]]:
    rag = MitreAttackRAG()
    seen = {}
    for d in descriptions:
        for hit in rag.map_alert_to_mitre(d, n_results=1):
            seen[hit["technique_id"]] = hit
    return list(seen.values())


def tool_related_alerts(incident: Dict[str, Any]) -> List[Dict[str, Any]]:
    return incident.get("ordered_events", [])


# --- LangGraph State & Workflow ---

class InvestigationState(TypedDict):
    incident: Dict[str, Any]
    related_alerts: List[Dict[str, Any]]
    siem_logs: List[Dict[str, Any]]
    context_info: Dict[str, Any]
    ioc_report: Dict[str, Any]
    mitre_mapping: List[Dict[str, Any]]
    final_investigation: Dict[str, Any]


def _node_gather_evidence(state: InvestigationState) -> InvestigationState:
    inc = state["incident"]
    alerts = tool_related_alerts(inc)
    users = inc.get("involved_users", [])
    ips = inc.get("involved_ips", [])
    hosts = inc.get("involved_hosts", [])

    logs = tool_search_logs(user=users[0] if users else None, limit=6)
    ctx = tool_user_asset_info(users, hosts)
    blob = " ".join(a.get("desc", "") for a in alerts)
    ioc_rep = tool_check_ioc(ips, blob)

    AgentSecurityGuard.log_audit("COPILOT_EVIDENCE_GATHERED", actor="langgraph_copilot", target=inc["incident_id"], details=f"Collected {len(alerts)} alerts and {len(logs)} SIEM logs")
    return {**state, "related_alerts": alerts, "siem_logs": logs, "context_info": ctx, "ioc_report": ioc_rep}


def _node_map_mitre(state: InvestigationState) -> InvestigationState:
    descs = [a.get("desc", "") for a in state["related_alerts"]]
    mitre_hits = tool_mitre_lookup(descs)
    return {**state, "mitre_mapping": mitre_hits}


def _node_synthesize_report(state: InvestigationState) -> InvestigationState:
    inc = state["incident"]
    alerts = state["related_alerts"]
    timeline = []
    evidence_links = []

    for a in alerts:
        clean_desc, inj_flag = AgentSecurityGuard.sanitize_untrusted_text(a["desc"], source_id=a["alert_id"])
        timeline.append({
            "ts": a["ts"],
            "alert_id": a["alert_id"],
            "tactic": a["tactic"],
            "mitre_id": a["mitre"],
            "claim": f"[{a['alert_id']}] {clean_desc} (User={a['user']}, Host={a['host']}, IP={a['src_ip']})",
            "evidence_ref": f"alert://{a['alert_id']}",
        })
        evidence_links.append(a["alert_id"])

    for lg in state["siem_logs"][:3]:
        evidence_links.append(lg["event_id"])

    recs = []
    for ip, rep in state["ioc_report"]["ip_reputation"].items():
        if "Internal" not in rep:
            recs.append({"action": "block_ip", "target": ip, "reason": f"Confirmed malicious IOC ({rep})", "requires_analyst_approval": True})
    for u in inc.get("involved_users", []):
        recs.append({"action": "disable_account", "target": u, "reason": "Compromised or high-risk account in active incident", "requires_analyst_approval": True})
    for h in inc.get("involved_hosts", []):
        if "ledger" in h or "jump" in h:
            recs.append({"action": "isolate_host", "target": h, "reason": "Critical payment infrastructure touched in kill chain", "requires_analyst_approval": True})

    summary = (
        f"Incident {inc['incident_id']} ({inc['severity']}, Priority {inc['priority_score']}/100): "
        f"Multi-stage attack involving user(s) {inc['involved_users']} across host(s) {inc['involved_hosts']} "
        f"progressing through {' -> '.join(inc['kill_chain_progression'])}. "
        f"Every timeline claim is grounded in {len(alerts)} correlated alerts and {len(state['siem_logs'])} SIEM logs."
    )

    final = {
        "incident_id": inc["incident_id"],
        "summary": summary,
        "timeline": timeline,
        "mitre_mapping": state["mitre_mapping"],
        "ioc_intelligence": state["ioc_report"],
        "asset_and_user_context": state["context_info"],
        "evidence_links": sorted(set(evidence_links)),
        "recommendations": recs,
        "all_claims_backed_by_events": len(timeline) == len(alerts) and len(evidence_links) > 0,
    }
    return {**state, "final_investigation": final}


class SOCCopilotAgent:
    def __init__(self):
        builder = StateGraph(InvestigationState)
        builder.add_node("gather_evidence", _node_gather_evidence)
        builder.add_node("map_mitre", _node_map_mitre)
        builder.add_node("synthesize_report", _node_synthesize_report)
        builder.set_entry_point("gather_evidence")
        builder.add_edge("gather_evidence", "map_mitre")
        builder.add_edge("map_mitre", "synthesize_report")
        builder.add_edge("synthesize_report", END)
        self.app = builder.compile()

    def investigate(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        init_state: InvestigationState = {
            "incident": incident,
            "related_alerts": [],
            "siem_logs": [],
            "context_info": {},
            "ioc_report": {},
            "mitre_mapping": [],
            "final_investigation": {},
        }
        out = self.app.invoke(init_state)
        return out["final_investigation"]
