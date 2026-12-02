# Week 14 Capstone: PayRah AI SOC Copilot for Cybersecurity

[![Python](https://img.shields.io/badge/Python-3.13-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/Agent-LangGraph%20Copilot-10B981.svg)](src/day4/investigation_agent.py)
[![FastAPI](https://img.shields.io/badge/FastAPI-SOC%20API-009688.svg)](src/api/app.py)
[![Docker](https://img.shields.io/badge/Docker-Redpanda%20%2B%20OpenSearch%20%2B%20Grafana-2496ED.svg)](docker-compose.yml)

**Client**: PayRah Payments (Pvt) Ltd. (50M log lines/day, 2,000 raw alerts/day, 95% false-positive baseline)  
**Ethics & Safety**: Uses strictly public/simulated datasets and controlled local attack replays. Never scans or tests external systems.

---

## 1. Architecture & Components
See [`docs/architecture_diagram.md`](docs/architecture_diagram.md) for the complete system diagram.

### Day 1 — Security Data Pipeline & Real-Time Streaming
- **Security Fundamentals ([docs/day1_security_fundamentals.md](docs/day1_security_fundamentals.md))**: SOC workflow, fintech threats, MITRE ATT&CK, SIEM/SOAR/UEBA, and MTTD/MTTR targets.
- **Streaming Pipeline (`src/day1/streaming_pipeline.py`)**: Multi-topic Redpanda/Kafka replay producers (`payrah.flows`, `payrah.syslogs`, `payrah.logins`, `payrah.emails`) + throughput benchmark (`> 200,000 events/sec` local broker replay).
- **Log Parsing (`src/day1/log_parser.py`)**: **Drain3** template clustering + domain regex extractors (**100.0% template grouping accuracy**).
- **ECS Normalization & SIEM Storage (`src/day1/ecs_normalizer.py`)**: Maps telemetry to ECS enriched with GeoIP & Asset CMDB, stored in **DuckDB SIEM** (`data/processed/payrah_siem.duckdb`) and OpenSearch-ready bulk schema.
- **Security EDA (`src/day1/security_eda.py`, `notebooks/01_Day1_PayRah_Security_EDA.ipynb`)**: Attack imbalance, failed logins by country/user, hourly patterns, and plots.

### Day 2 — Intrusion Detection, Anomaly Detection & UEBA
- **Supervised IDS (`src/day2/supervised_ids.py`)**: Balanced Random Forest, XGBoost, and LightGBM + per-class metrics, estimated FP/day, and **SHAP** importance.
- **Unsupervised Anomaly (`src/day2/unsupervised_anomaly.py`)**: Isolation Forest, One-Class SVM, and PyTorch Autoencoder trained **strictly on normal traffic**, tested on unseen exfiltration.
- **Log Anomaly (`src/day2/log_anomaly.py`)**: Template counts + Isolation Forest vs **DeepLog-style LSTM**.
- **UEBA (`src/day2/ueba.py`)**: Per-user baselines, impossible travel, brute force, unauthorized ledger access, and exponentially decaying risk scores.
- **Alert Scoring (`src/day2/run_day2.py`)**: Calibrated severity + plain-language reasons vs Sigma rules (**>= 70% reduction in low-value alerts**).

### Day 3 — Phishing Detection, MITRE ATT&CK & Alert Correlation
- **Phishing & URL Classifier (`src/day3/phishing_detector.py`)**: TF-IDF+LR vs Neural Classifier vs LLM Policy Scorer across English & **UrduLish** lures, employee-friendly explanations, and `Report Phishing` feedback loop.
- **MITRE ATT&CK RAG & IOCs (`src/day3/mitre_intel.py`)**: ChromaDB ATT&CK retrieval + regex IOC extraction (IPs, URLs, domains, SHA256, CVEs) with Precision/Recall evaluation.
- **Alert Correlation (`src/day3/alert_correlation.py`)**: NetworkX correlation graph compressing **3 simulated multi-stage attack campaigns** (Phishing->Exfil, SSH->NewAdmin, Insider) into **exactly 3 ordered Incidents**.

### Day 4 — LangGraph SOC Copilot, NL Hunting & Playbooks
- **Investigation Agent (`src/day4/investigation_agent.py`)**: **LangGraph `StateGraph`** with 5 read-only tools producing grounded summaries, timelines, ATT&CK mappings, evidence links (`100% event-backed`), and recommendations.
- **NL Threat Hunting (`src/day4/nl_threat_hunter.py`)**: Translates English & **UrduLish** (*"Is hafte naye countries se kitne failed logins hue?"*) into safe read-only SQL across 30 test questions (including SQLi blocks).
- **SOAR Playbooks (`src/day4/playbooks.py`)**: `block_ip`, `disable_account`, `isolate_host`, `quarantine_email` — mandatory analyst approval, audit log, and rollback.
- **Agent Security (`src/day4/agent_security.py`)**: Neutralizes embedded prompt injections in logs/emails, blocks destructive SQL, masks PAN/CNIC/keys, and writes `copilot_audit_log.jsonl`.
- **Incident Reports (`src/day4/incident_reports.py`)**: Technical, CISO Executive, and SBP Regulatory Draft exported to **`.docx` and `.pdf`** (`reports/`).

### Day 5 — Evaluation, Adversarial Testing, Deployment & Handover
- **E2E Replay (`src/day5/e2e_evaluation.py`)** & **Adversarial Hardening (`src/day5/adversarial_testing.py`)**.
- **Deployment & Observability**: `Dockerfile`, `docker-compose.yml` (Redpanda, OpenSearch, Copilot API, Analyst UI, Prometheus, Grafana), CI workflow (`.github/workflows/ci.yml`), FastAPI (`src/api/app.py`), Streamlit UI (`src/ui/app.py`), and 10-minute CISO Demo (`scripts/run_demo.py`).

---

## 2. Quick Start & Verification

```bash
pip install -r week14/requirements.txt

# Execute Days 1-4 pipelines + Day 5 Demo & E2E/Adversarial Eval
python -m week14.src.day1.run_day1
python -m week14.src.day2.run_day2
python -m week14.src.day3.run_day3
python -m week14.src.day4.run_day4
python -m week14.scripts.run_demo

# Run automated pytest verification suite
python -m pytest week14/tests/test_week14_all.py -v

# Launch Copilot API & Analyst Command Center
uvicorn week14.src.api.app:app --port 8000
streamlit run week14/src/ui/app.py
```
