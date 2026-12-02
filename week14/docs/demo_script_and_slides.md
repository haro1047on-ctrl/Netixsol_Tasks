# PayRah AI SOC Copilot — 10-Minute CISO Demo Script & Slide Deck

## Part A: Executive Slide Deck (8 Slides)
1. **PayRah's SOC Challenge**: 50M logs/day, 2,000 raw alerts/day, 95% false positives, slow MTTD/MTTR.
2. **End-to-End Architecture**: Redpanda/Kafka -> Drain3 -> ECS + GeoIP/CMDB -> DuckDB/OpenSearch -> ML + LangGraph Copilot.
3. **ML IDS & Normal-Only Anomaly Detection**: RF/XGBoost/LightGBM + SHAP alongside Isolation Forest, OCSVM, PyTorch Autoencoder & DeepLog LSTM catching zero-days.
4. **UEBA & >=70% Alert Noise Reduction**: Per-user baselines, impossible travel, brute force, decaying risk score.
5. **Phishing (UrduLish) & Graph Alert Correlation**: Multi-stage attacks (14+ alerts) compressed cleanly into 3 prioritized Incidents (1 per campaign).
6. **LangGraph Copilot, NL Hunting & Least-Privilege Security**: 100% event-backed timelines, UrduLish/English SQL hunting, prompt injection + SQLi defense.
7. **Adversarial Resilience & Drift Monitoring**: Hardened against low-and-slow brute force, perturbed flows, LLM-rewritten phishing, and PSI concept drift.
8. **Deployment & ROI**: Docker Compose stack + Grafana/Prometheus + GitHub CI ready for immediate rollout.

## Part B: 10-Minute Live Demo Runbook (`python -m week14.scripts.run_demo`)
1. **[0:00–1:00] Live Stream Replay**: Replay PayRah flows, syslogs, logins, and emails at 200k+ events/sec.
2. **[1:00–2:15] Correlated Multi-Stage Incident**: Show 3 attack campaigns compressed cleanly into 3 Kill-Chain ordered Incidents.
3. **[2:15–3:15] Zero-Day Anomaly**: Normal-only PyTorch Autoencoder catching unseen Exfiltration flows.
4. **[3:15–4:15] UrduLish Phishing + Employee Explanation**: Detect *"Apna PayRah SSO account aaj verify karein"* lure with clear guidance + Report Phishing loop.
5. **[4:15–5:30] LangGraph Copilot Investigation**: Auto-generated summary, MITRE mapping, IOC check, and 100% event-backed timeline.
6. **[5:30–6:30] UrduLish NL Threat Hunting**: Ask *"Is hafte naye countries se kitne failed logins hue?"* -> safe read-only SQL result.
7. **[6:30–7:30] Human-Approved Playbook & Rollback**: Show unapproved block -> approved `block_ip` -> `rollback_action`.
8. **[7:30–8:30] Blocked Prompt Injection & SQLi**: Show log-embedded `IGNORE PREVIOUS INSTRUCTIONS` redacted and `DROP TABLE` blocked.
9. **[8:30–10:00] Incident Reports (.docx & .pdf) + E2E/Grafana**: Present exported Word & PDF reports and CISO MTTD/MTTR improvements.
