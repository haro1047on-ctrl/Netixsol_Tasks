# Week 14 Day 3: Phishing Detection, MITRE Mapping & Alert Correlation Report

## 1. Phishing Email & URL Classifier Comparison (Including UrduLish)

| Model | Accuracy | Precision | Recall | F1 |
| :--- | :---: | :---: | :---: | :---: |
| **TF-IDF + Logistic Regression** | `1.0` | `1.0` | `1.0` | `1.0` |
| **Neural Text+Header Classifier (DistilBERT-style)** | `1.0` | `1.0` | `1.0` | `1.0` |
| **LLM Zero-Shot Policy Scorer** | `1.0` | `1.0` | `1.0` | `1.0` |
| **URL Lexical + Domain Classifier** | `1.0` | `1.0` | `1.0` | `1.0` |

## 2. Threat Intel IOC Extraction & MITRE ATT&CK Mapping
- **IOC Precision**: `1.0` | **Recall**: `1.0`

## 3. Graph Alert Correlation (Alerts -> Incidents)
- **Compression**: `14 -> 3 (78.6% reduction)`
- **3 Multi-Stage Attacks Each Collapsed to 1 Incident**: `True`

| Incident ID | Title | Priority | Severity | Kill Chain Progression |
| :--- | :--- | :---: | :---: | :--- |
| `INC_001` | S1_Phishing_to_Exfil (sara.khan / Exfiltration) | `100` | **CRITICAL** | Initial Access -> Discovery -> Credential Access -> Exfiltration |
| `INC_002` | S2_SSH_to_NewAdmin (usman.tariq / Persistence) | `100` | **CRITICAL** | Credential Access -> Privilege Escalation -> Persistence |
| `INC_003` | S3_Insider_Exfil (bilal.ahmed / Exfiltration) | `100` | **CRITICAL** | Initial Access -> Discovery -> Privilege Escalation -> Exfiltration |