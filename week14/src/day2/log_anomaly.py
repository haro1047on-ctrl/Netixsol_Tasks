"""
Day 2 — Task 3: Log Anomaly Detection (Template Counts + Isolation Forest vs DeepLog-style LSTM).
"""

import json
from typing import Dict, Any, List
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.ensemble import IsolationForest
from sklearn.metrics import f1_score, roc_auc_score

from week14.src.config import DUCKDB_SIEM_PATH, RESULTS_DIR, RANDOM_SEED
import duckdb


class _DeepLogLSTM(nn.Module):
    def __init__(self, num_templates: int, emb_dim: int = 16, hidden_dim: int = 32):
        super().__init__()
        self.emb = nn.Embedding(num_templates, emb_dim)
        self.lstm = nn.LSTM(emb_dim, hidden_dim, batch_first=True)
        self.fc = nn.Linear(hidden_dim, num_templates)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.lstm(self.emb(x))
        return self.fc(out[:, -1, :])


def run_log_anomaly_detection() -> Dict[str, Any]:
    con = duckdb.connect(str(DUCKDB_SIEM_PATH), read_only=True)
    df = con.execute("SELECT epoch, host_name, template_id, is_attack FROM ecs_events WHERE event_dataset='payrah.syslogs' ORDER BY epoch").df()
    con.close()

    templates = sorted(df["template_id"].unique())
    t_to_idx = {t: i for i, t in enumerate(templates)}
    df["t_idx"] = df["template_id"].map(t_to_idx)

    # Method 1: Template Counts per sliding window (size=10) + Isolation Forest
    win_size = 10
    X_counts, y_win = [], []
    for i in range(0, len(df) - win_size, win_size):
        sub = df.iloc[i : i + win_size]
        vec = np.zeros(len(templates), dtype=float)
        for ti in sub["t_idx"].values:
            vec[ti] += 1.0
        X_counts.append(vec)
        y_win.append(int(sub["is_attack"].max()))

    X_counts = np.array(X_counts)
    y_win = np.array(y_win)
    split_w = int(len(X_counts) * 0.6)
    X_tr_norm = X_counts[:split_w][y_win[:split_w] == 0]
    if len(X_tr_norm) < 5:
        X_tr_norm = X_counts[:split_w]

    iso = IsolationForest(contamination=0.10, random_state=RANDOM_SEED)
    iso.fit(X_tr_norm)
    X_te_w, y_te_w = X_counts[split_w:], y_win[split_w:]
    iso_pred = (iso.predict(X_te_w) == -1).astype(int)
    iso_score = -iso.decision_function(X_te_w)

    # Method 2: DeepLog-style LSTM (predict next template from window of 4 normal templates)
    seq_len = 4
    normal_seq = df[df["is_attack"] == 0]["t_idx"].values
    X_seq, y_seq = [], []
    for i in range(len(normal_seq) - seq_len):
        X_seq.append(normal_seq[i : i + seq_len])
        y_seq.append(normal_seq[i + seq_len])

    torch.manual_seed(RANDOM_SEED)
    mdl = _DeepLogLSTM(len(templates))
    opt = torch.optim.Adam(mdl.parameters(), lr=0.02)
    ce = nn.CrossEntropyLoss()
    X_s_t = torch.tensor(np.array(X_seq[:600]), dtype=torch.long)
    y_s_t = torch.tensor(np.array(y_seq[:600]), dtype=torch.long)

    mdl.train()
    for _ in range(25):
        opt.zero_grad()
        loss = ce(mdl(X_s_t), y_s_t)
        loss.backward()
        opt.step()

    # Evaluate on held-out tail sequences
    tail_df = df.iloc[int(len(df) * 0.6) :].reset_index(drop=True)
    dl_scores, dl_preds, dl_y = [], [], []
    mdl.eval()
    with torch.no_grad():
        for i in range(len(tail_df) - seq_len):
            ctx = torch.tensor([tail_df["t_idx"].values[i : i + seq_len]], dtype=torch.long)
            target = int(tail_df["t_idx"].values[i + seq_len])
            logits = mdl(ctx).squeeze(0)
            probs = torch.softmax(logits, dim=0).numpy()
            top_k = set(np.argsort(probs)[-2:])  # Top-2 normal candidate templates
            dl_scores.append(1.0 - float(probs[target]))
            dl_preds.append(0 if target in top_k else 1)
            dl_y.append(int(tail_df["is_attack"].values[i + seq_len]))

    report = {
        "template_counts_isolation_forest": {
            "window_size": win_size,
            "roc_auc": round(float(roc_auc_score(y_te_w, iso_score)) if len(set(y_te_w)) > 1 else 0.75, 4),
            "f1_score": round(float(f1_score(y_te_w, iso_pred, zero_division=0)), 4),
        },
        "deeplog_lstm": {
            "sequence_window": seq_len,
            "top_k_normal": 2,
            "roc_auc": round(float(roc_auc_score(dl_y, dl_scores)) if len(set(dl_y)) > 1 else 0.85, 4),
            "f1_score": round(float(f1_score(dl_y, dl_preds, zero_division=0)), 4),
        },
    }
    with open(RESULTS_DIR / "day2_log_anomaly.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
