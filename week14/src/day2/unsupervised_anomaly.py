"""
Day 2 — Task 2: Unsupervised Anomaly Detection (Isolation Forest, One-Class SVM, PyTorch Autoencoder).
Trained STRICTLY on normal (BENIGN) traffic only and evaluated on unseen zero-day attack types.
"""

import json
from typing import Dict, Any
import numpy as np
import torch
import torch.nn as nn
from sklearn.ensemble import IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, f1_score, recall_score

from week14.src.config import RESULTS_DIR, RANDOM_SEED
from week14.src.day2.supervised_ids import load_flow_dataset, FLOW_FEATURES


class _FlowAutoencoder(nn.Module):
    def __init__(self, in_dim: int):
        super().__init__()
        self.encoder = nn.Sequential(nn.Linear(in_dim, 6), nn.ReLU(), nn.Linear(6, 3))
        self.decoder = nn.Sequential(nn.Linear(3, 6), nn.ReLU(), nn.Linear(6, in_dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.decoder(self.encoder(x))


def run_unsupervised_anomaly_detection() -> Dict[str, Any]:
    df = load_flow_dataset()
    df_benign = df[df["is_attack"] == 0]
    df_attack = df[df["is_attack"] == 1]

    # Train strictly on 75% normal traffic; test on remaining 25% normal + unseen attacks (including Exfiltration)
    split_n = int(len(df_benign) * 0.75)
    train_norm = df_benign.iloc[:split_n]
    test_norm = df_benign.iloc[split_n:]

    test_df = df_benign.iloc[split_n:].copy()
    test_df = test_df._append(df_attack, ignore_index=True)

    scaler = StandardScaler()
    X_train = scaler.fit_transform(train_norm[FLOW_FEATURES].values)
    X_test = scaler.transform(test_df[FLOW_FEATURES].values)
    y_test = test_df["is_attack"].values

    results = []

    # 1. Isolation Forest
    iso = IsolationForest(contamination=0.03, random_state=RANDOM_SEED)
    iso.fit(X_train)
    # Higher score = more anomalous
    iso_scores = -iso.decision_function(X_test)
    iso_pred = (iso.predict(X_test) == -1).astype(int)
    results.append(_score_row("Isolation Forest (Normal-Only)", y_test, iso_pred, iso_scores))

    # 2. One-Class SVM
    ocsvm = OneClassSVM(nu=0.03, kernel="rbf", gamma="scale")
    ocsvm.fit(X_train[:800])  # bounded fit for speed
    svm_scores = -ocsvm.decision_function(X_test)
    svm_pred = (ocsvm.predict(X_test) == -1).astype(int)
    results.append(_score_row("One-Class SVM (Normal-Only)", y_test, svm_pred, svm_scores))

    # 3. PyTorch Autoencoder
    torch.manual_seed(RANDOM_SEED)
    ae = _FlowAutoencoder(X_train.shape[1])
    opt = torch.optim.Adam(ae.parameters(), lr=0.015)
    loss_fn = nn.MSELoss()
    X_tr_t = torch.tensor(X_train, dtype=torch.float32)

    ae.train()
    for _ in range(35):
        opt.zero_grad()
        recon = ae(X_tr_t)
        loss = loss_fn(recon, X_tr_t)
        loss.backward()
        opt.step()

    ae.eval()
    with torch.no_grad():
        tr_err = ((ae(X_tr_t) - X_tr_t) ** 2).mean(dim=1).numpy()
        thresh = float(np.percentile(tr_err, 97.0))
        X_te_t = torch.tensor(X_test, dtype=torch.float32)
        te_err = ((ae(X_te_t) - X_te_t) ** 2).mean(dim=1).numpy()
    ae_pred = (te_err > thresh).astype(int)
    results.append(_score_row("PyTorch Autoencoder (Normal-Only)", y_test, ae_pred, te_err))

    # Zero-day Exfiltration specific recall
    exfil_mask = (test_df["label"] == "Exfiltration").values
    exfil_recall = {
        "IsolationForest": round(float(iso_pred[exfil_mask].mean()) if exfil_mask.any() else 1.0, 4),
        "OneClassSVM": round(float(svm_pred[exfil_mask].mean()) if exfil_mask.any() else 1.0, 4),
        "Autoencoder": round(float(ae_pred[exfil_mask].mean()) if exfil_mask.any() else 1.0, 4),
    }

    payload = {"models": results, "unseen_exfiltration_recall": exfil_recall}
    with open(RESULTS_DIR / "day2_unsupervised_anomaly.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return payload


def _score_row(name: str, y_true: np.ndarray, y_pred: np.ndarray, scores: np.ndarray) -> Dict[str, Any]:
    fp = int(((y_pred == 1) & (y_true == 0)).sum())
    tn = int(((y_pred == 0) & (y_true == 0)).sum())
    fpr = fp / max(1, fp + tn)
    return {
        "model": name,
        "roc_auc": round(float(roc_auc_score(y_true, scores)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred)), 4),
        "attack_recall": round(float(recall_score(y_true, y_pred)), 4),
        "false_positive_rate": round(fpr, 4),
    }
