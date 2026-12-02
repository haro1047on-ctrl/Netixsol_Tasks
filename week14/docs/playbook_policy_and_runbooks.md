# PayRah SOC — Playbook Policy & Analyst Runbooks

## 1. Human-in-the-Loop Playbook Governance
- **Supported Containment Actions**: `block_ip`, `disable_account`, `isolate_host`, `quarantine_email`.
- **Mandatory Approval Gate**: Zero automated destructive/containment actions may execute without an explicit `approved_by` SOC analyst or CISO identity. Unapproved calls return `PENDING_ANALYST_APPROVAL`.
- **Auditability & Rollback**: Every executed action records a unique `action_id` in `copilot_audit_log.jsonl` and supports 1-click state restoration via `rollback_action(action_id)`.

## 2. Analyst Triage Runbook
1. **Monitor Incident Queue**: Focus on correlated incidents (`INC_001+`, Priority >= 60) rather than raw individual alerts.
2. **Review Copilot Timeline**: Verify MITRE ATT&CK progression and click linked `event_id`s in DuckDB SIEM / OpenSearch.
3. **Run Ad-Hoc Threat Hunts**: Query SIEM in UrduLish or English via the NL Threat Hunter (strictly read-only `SELECT`).
4. **Approve & Verify Containment**: Approve recommended playbooks (`block_ip` / `disable_account`), export `.docx`/`.pdf` report for CISO & SBP compliance, and rollback if false positive.
5. **Never Scan External Systems**: All testing strictly uses public/simulated PayRah datasets.
