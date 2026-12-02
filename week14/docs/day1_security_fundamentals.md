# Week 14 Day 1: Security Fundamentals & PayRah SOC Architecture

**Client**: PayRah Payments (Pvt) Ltd.  
**Telemetry Scale**: 50,000,000 log lines/day | 2,000 raw alerts/day (95% false positive baseline)

---

## 1. Modern SOC Operational Flow
1. **Collection & Ingestion**: Endpoints, firewalls, Kubernetes API gateways, auth servers (SSH/SSO), and email gateways stream telemetry into Kafka/Redpanda topics.
2. **Parsing & Normalization**: Raw syslog/JSON/flows are templated (Drain3 + Regex) and normalized to **ECS (Elastic Common Schema)** enriched with GeoIP, CMDB asset criticality, and HR user context.
3. **Detection & Enrichment**:
   - **Rule-based (SIEM / Sigma)**: Known IOCs and threshold rules.
   - **ML IDS & Anomaly Detection**: Supervised classifiers (RF/XGBoost/LightGBM) + Unsupervised (Isolation Forest, Autoencoder, DeepLog LSTM).
   - **UEBA**: Behavioral baselines per user (impossible travel, off-hours ledger access, decaying risk score).
4. **Correlation & Investigation (SOAR + AI Copilot)**: Graph correlation compresses hundreds of noisy alerts into ordered multi-stage Incidents mapped to **MITRE ATT&CK**, investigated by an agentic LangGraph Copilot.
5. **Containment & Recovery**: Human-approved playbooks (`block_ip`, `disable_account`, `isolate_host`, `quarantine_email`) with full audit logging and rollback capability.

---

## 2. Common Fintech & Payments Threat Landscape
- **Credential Stuffing & Brute Force**: Automated SSH/API login sprays targeting payment portals and admin jump boxes.
- **Business Email Compromise (BEC) & Phishing**: Targeted UrduLish/English lures impersonating SBP compliance, HR payroll, or PayRah IT (`payrah-sec-verify.com`) to harvest SSO tokens.
- **API & Transaction Fraud / Abuse**: High-rate probing of `/v1/transfers` and unauthorized privilege escalation on ledger DBs.
- **Insider Threat & Data Exfiltration**: Off-hours bulk customer KYC/PAN CSV downloads sent to external personal cloud storage.

---

## 3. MITRE ATT&CK, SIEM, SOAR & UEBA
| Component | Role in PayRah SOC |
| :--- | :--- |
| **MITRE ATT&CK** | Standard adversarial taxonomy (`Initial Access T1566`, `Credential Access T1110`, `Privilege Escalation T1078/T1136`, `Exfiltration T1041`). |
| **SIEM** | Centralized log storage, ECS indexing, fast SQL/full-text search (OpenSearch / ClickHouse / DuckDB) & correlation rules. |
| **SOAR** | Automated playbook orchestration (`block_ip`, `quarantine_email`) with human-in-the-loop approval gates & rollback. |
| **UEBA** | User & Entity Behavior Analytics tracking per-user baselines, impossible travel, and dynamic decaying risk scores. |

---

## 4. Key SOC KPIs: MTTD & MTTR
- **MTTD (Mean Time to Detect)**: Average time from initial malicious action to validated incident alert. Baseline PayRah MTTD = hours due to 95% alert fatigue; Copilot target = **< 2 minutes**.
- **MTTR (Mean Time to Respond / Contain)**: Average time from detection to containment execution. Copilot target = **< 10 minutes** (pre-investigated timeline + 1-click analyst-approved playbook).
