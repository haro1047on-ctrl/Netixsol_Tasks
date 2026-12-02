# PayRah AI SOC Copilot — Model Cards

## 1. Supervised Intrusion Detection (RF / XGBoost / LightGBM)
- **Inputs**: 8 flow features (`dst_port`, `bytes_in`, `bytes_out`, `packets_per_sec`, `flow_duration_ms`, `syn_flag_cnt`, `bytes_ratio`, `is_privileged_port`).
- **Imbalance Handling**: `class_weight='balanced'` and per-class metrics across `BENIGN`, `DDoS`, `PortScan`, `BruteForce`, `Exfiltration`.
- **Explainability**: `shap.TreeExplainer` surfaces top flow features driving each decision.

## 2. Normal-Only Unsupervised Anomaly Suite (Isolation Forest, One-Class SVM, PyTorch Autoencoder, DeepLog LSTM)
- **Design**: Trained **strictly on benign baseline traffic** (`is_attack == 0`) to detect zero-day / unseen attack classes (e.g., throttled Exfiltration).
- **DeepLog LSTM**: Sequence model predicting next `Drain3` log template ID from prior 4 events.

## 3. Phishing Email & URL Classifier (English + UrduLish)
- **Models Evaluated**: TF-IDF + Logistic Regression, Neural Text+Header Classifier, and Zero-Shot Policy Scorer.
- **Hardening**: Fuses SPF/DKIM authentication checks with `*.payrah.pk` lookalike detection so polite LLM-rewritten UrduLish BEC lures cannot evade.

## 4. LangGraph Investigation Agent & NL Threat Hunter
- **Grounding Invariant**: Every timeline claim explicitly cites an `event_id` or `alert_id`.
- **Safety Invariant**: Untrusted logs/emails are sanitized against prompt injection (`AgentSecurityGuard`) and NL queries are restricted to read-only `SELECT` SQL.
