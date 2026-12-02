# Week 14 Day 2: Intrusion Detection, Anomaly Detection & UEBA Report

## 1. Supervised IDS Comparison (Balanced Training + SHAP)

| Model | Macro-F1 | Binary ROC-AUC | False Positive Rate | Est. FP / Day (2k Alerts) |
| :--- | :---: | :---: | :---: | :---: |
| **RandomForest (balanced)** | `0.851` | `1.0` | `0.0` | `0.0` |
| **XGBoost (weighted)** | `0.8733` | `1.0` | `0.0` | `0.0` |
| **LightGBM (balanced)** | `0.7935` | `1.0` | `0.0` | `0.0` |

## 2. Unsupervised Anomaly Detection (Trained Strictly on Normal Traffic)

| Model | ROC-AUC | F1 Score | Attack Recall | FPR |
| :--- | :---: | :---: | :---: | :---: |
| **Isolation Forest (Normal-Only)** | `0.8809` | `0.5105` | `0.3861` | `0.0434` |
| **One-Class SVM (Normal-Only)** | `1.0` | `0.8876` | `1.0` | `0.0868` |
| **PyTorch Autoencoder (Normal-Only)** | `1.0` | `0.9723` | `1.0` | `0.0195` |

## 3. Log Anomaly Detection & UEBA
- **Template Counts + Isolation Forest**: ROC-AUC `0.5609`
- **DeepLog-style LSTM**: ROC-AUC `1.0`
- **UEBA Impossible Travel + Brute Force Demo**: Final Decaying Risk Score = `100.0 / 100`

## 4. Alert Reduction vs Sigma Baseline
- **Raw Sigma Alerts**: `1371` -> **ML + UEBA Scored Alerts**: `297` (**78.34% reduction**, target >= 70% met).