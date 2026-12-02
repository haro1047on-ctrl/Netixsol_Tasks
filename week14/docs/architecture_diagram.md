# PayRah AI SOC Copilot — End-to-End Architecture

```mermaid
flowchart TB
    subgraph Telemetry["1. PayRah Telemetry Streams (50M logs/day)"]
        FLOWS["Network Flows (CIC/UNSW)"]
        SYSLOG["SSH / Sudo / Nginx / Postgres Logs"]
        LOGINS["SSO & VPN Auth Logins"]
        EMAILS["Email Gateway (English & UrduLish)"]
    end

    subgraph StreamingAndSIEM["2. Real-Time Pipeline & Storage"]
        KAFKA["Redpanda / Kafka Topics"]
        DRAIN["Drain3 Template Miner + Regex Parsers"]
        ECS["ECS Normalizer + GeoIP + Asset CMDB"]
        SIEM[("DuckDB / OpenSearch SIEM")]
    end

    subgraph DetectionLayer["3. Multi-Layer Detection & Correlation"]
        SUP["Supervised IDS (RF, XGBoost, LightGBM + SHAP)"]
        UNSUP["Normal-Only Anomaly (IF, OCSVM, PyTorch AE, DeepLog LSTM)"]
        UEBA["UEBA (Impossible Travel, Brute Force, Decaying Risk)"]
        PHISH["Phishing & URL Classifier + MITRE ATT&CK RAG"]
        CORR["NetworkX Alert Correlation Graph (Alerts -> Incidents)"]
    end

    subgraph CopilotAndSOAR["4. LangGraph Copilot, Security Guard & SOAR"]
        GUARD["Prompt Injection Guard + Read-Only SQL Gate + PII Masking"]
        AGENT["LangGraph Investigation Agent (Event-Backed Timeline)"]
        HUNT["NL Threat Hunter (UrduLish/English -> DuckDB SQL)"]
        SOAR["Human-Approved Playbooks (block_ip, disable_account, isolate_host, quarantine_email) + Rollback"]
        REPORTS["Word (.docx) & PDF Incident Reports"]
    end

    subgraph MonitoringAndUI["5. Analyst UI & Observability"]
        API["FastAPI Copilot API (:8000)"]
        UI["Streamlit SOC Command Center (:8501)"]
        PROM["Prometheus + Grafana (MTTD/MTTR & PSI Drift)"]
    end

    Telemetry --> KAFKA --> DRAIN --> ECS --> SIEM
    SIEM --> DetectionLayer --> CORR
    CORR --> GUARD --> AGENT --> REPORTS
    SIEM --> HUNT
    AGENT --> SOAR
    API --> UI
    API --> PROM
```
