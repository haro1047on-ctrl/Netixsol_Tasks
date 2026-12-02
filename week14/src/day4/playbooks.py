"""
Day 4 — Task 3: SOAR Response Playbooks with Human Analyst Approval, Audit Logging & Rollback.
Simulated actions: block_ip, disable_account, isolate_host, quarantine_email.
"""

import json
from datetime import datetime, timezone
from typing import Dict, Any, List

from week14.src.config import RESULTS_DIR
from week14.src.day4.agent_security import AgentSecurityGuard


class SOARPlaybookEngine:
    """
    Executes simulated containment actions ONLY after explicit analyst approval,
    tracks active containment state, logs every action, and supports safe rollback.
    """

    SUPPORTED_ACTIONS = {"block_ip", "disable_account", "isolate_host", "quarantine_email"}

    def __init__(self):
        self.active_state: Dict[str, Dict[str, Any]] = {
            "blocked_ips": {},
            "disabled_accounts": {},
            "isolated_hosts": {},
            "quarantined_emails": {},
        }
        self.history: List[Dict[str, Any]] = []

    def execute_playbook(
        self,
        action: str,
        target: str,
        incident_id: str,
        approved_by: str | None,
    ) -> Dict[str, Any]:
        if action not in self.SUPPORTED_ACTIONS:
            return {"status": "ERROR", "reason": f"Unsupported playbook action: {action}"}

        if not approved_by or not approved_by.strip():
            AgentSecurityGuard.log_audit("PLAYBOOK_DENIED_NO_APPROVAL", actor="soar", target=target, details=f"{action} blocked pending human approval")
            return {"status": "PENDING_ANALYST_APPROVAL", "action": action, "target": target, "executed": False}

        action_id = f"PB_{len(self.history)+1:04d}"
        ts = datetime.now(timezone.utc).isoformat()
        bucket_map = {
            "block_ip": "blocked_ips",
            "disable_account": "disabled_accounts",
            "isolate_host": "isolated_hosts",
            "quarantine_email": "quarantined_emails",
        }
        bucket = bucket_map[action]
        self.active_state[bucket][target] = {"action_id": action_id, "incident_id": incident_id, "approved_by": approved_by, "ts": ts}

        rec = {
            "action_id": action_id,
            "action": action,
            "target": target,
            "incident_id": incident_id,
            "approved_by": approved_by,
            "status": "EXECUTED",
            "rolled_back": False,
            "ts": ts,
        }
        self.history.append(rec)
        AgentSecurityGuard.log_audit("PLAYBOOK_EXECUTED", actor=approved_by, target=target, details=f"{action_id}: {action} for {incident_id}")
        return rec

    def rollback_action(self, action_id: str, requested_by: str) -> Dict[str, Any]:
        for rec in self.history:
            if rec["action_id"] == action_id and not rec["rolled_back"]:
                bucket_map = {
                    "block_ip": "blocked_ips",
                    "disable_account": "disabled_accounts",
                    "isolate_host": "isolated_hosts",
                    "quarantine_email": "quarantined_emails",
                }
                bucket = bucket_map[rec["action"]]
                self.active_state[bucket].pop(rec["target"], None)
                rec["rolled_back"] = True
                rec["status"] = "ROLLED_BACK"
                rec["rollback_by"] = requested_by
                AgentSecurityGuard.log_audit("PLAYBOOK_ROLLED_BACK", actor=requested_by, target=rec["target"], details=f"Reverted {action_id} ({rec['action']})")
                return rec
        return {"status": "NOT_FOUND_OR_ALREADY_REVERTED", "action_id": action_id}
