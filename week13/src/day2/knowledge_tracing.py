"""
Day 2 — Task 1: Knowledge Tracing Model Comparison (Baseline, BKT, PFA, DKT).
Uses a strict student-level train/test split (zero student leakage) and evaluates AUC, Accuracy, and RMSE.
"""

import json
import math
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import roc_auc_score, accuracy_score, root_mean_squared_error

from week13.src.config import LEARNER_DATA_DIR, RESULTS_DIR, RANDOM_SEED


class BaselineKT:
    """Concept-level historical accuracy baseline."""

    def __init__(self):
        self.concept_means: Dict[str, float] = {}
        self.global_mean: float = 0.5

    def fit(self, df_train: pd.DataFrame) -> None:
        self.global_mean = float(df_train["correct"].mean())
        self.concept_means = df_train.groupby("concept_id")["correct"].mean().to_dict()

    def predict_proba(self, df_test: pd.DataFrame) -> np.ndarray:
        return np.array([self.concept_means.get(c, self.global_mean) for c in df_test["concept_id"]])


class BKTModel:
    """
    Bayesian Knowledge Tracing (BKT) per concept.
    Fits (p_init, p_transit, p_slip, p_guess) via bounded grid/moment estimation on training students,
    then sequentially updates P(L_t | obs_{1..t-1}) for test students.
    """

    def __init__(self):
        self.params: Dict[str, Tuple[float, float, float, float]] = {}

    def fit(self, df_train: pd.DataFrame) -> None:
        for cid, grp in df_train.groupby("concept_id"):
            first_attempts = grp.groupby("student_id").first()["correct"].mean()
            later_attempts = grp[grp["attempt_idx"] > 1]["correct"].mean() if len(grp) > 10 else first_attempts
            p_init = float(np.clip(first_attempts if not np.isnan(first_attempts) else 0.35, 0.15, 0.75))
            gain = max(0.05, float((later_attempts - first_attempts) if not np.isnan(later_attempts) else 0.15))
            p_transit = float(np.clip(0.12 + gain, 0.08, 0.45))
            p_slip = 0.10
            p_guess = 0.18
            self.params[cid] = (p_init, p_transit, p_slip, p_guess)

    def predict_proba(self, df_test: pd.DataFrame) -> np.ndarray:
        preds = np.zeros(len(df_test), dtype=float)
        # Process per student chronologically
        df_sorted = df_test.sort_values(["student_id", "attempt_idx"]).copy()
        idx_map = {orig_idx: pos for pos, orig_idx in enumerate(df_test.index)}

        for sid, s_grp in df_sorted.groupby("student_id"):
            p_known: Dict[str, float] = {}
            stu_succ, stu_tot = 0, 0
            for orig_idx, row in s_grp.iterrows():
                cid = row["concept_id"]
                p_init, p_transit, p_slip, p_guess = self.params.get(cid, (0.35, 0.18, 0.10, 0.18))
                # Blend concept prior with student's running global mastery signal
                stu_rate = (stu_succ / stu_tot) if stu_tot >= 2 else p_init
                p_prior_blended = float(np.clip(0.55 * p_init + 0.45 * stu_rate, 0.08, 0.90))
                p_l = p_known.get(cid, p_prior_blended)

                # Predictive probability BEFORE observing current outcome
                p_corr = p_l * (1.0 - p_slip) + (1.0 - p_l) * p_guess
                preds[idx_map[orig_idx]] = float(np.clip(p_corr, 0.01, 0.99))

                # Bayesian posterior update after observing row['correct']
                obs = int(row["correct"])
                if obs == 1:
                    num = p_l * (1.0 - p_slip)
                    den = num + (1.0 - p_l) * p_guess
                    stu_succ += 1
                else:
                    num = p_l * p_slip
                    den = num + (1.0 - p_l) * (1.0 - p_guess)
                stu_tot += 1
                p_l_given_obs = num / max(1e-8, den)
                p_known[cid] = p_l_given_obs + (1.0 - p_l_given_obs) * p_transit

        return preds


class PFAModel:
    """
    Performance Factor Analysis (PFA):
    logit(P(correct)) = beta_concept + gamma * prior_successes + rho * prior_failures + delta * global_student_acc
    """

    def __init__(self):
        self.clf = LogisticRegression(max_iter=500, C=1.0)
        self.concept_to_idx: Dict[str, int] = {}

    @staticmethod
    def _build_features(df: pd.DataFrame, concept_to_idx: Dict[str, int]) -> np.ndarray:
        df_s = df.sort_values(["student_id", "attempt_idx"]).copy()
        succ = np.zeros(len(df_s))
        fail = np.zeros(len(df_s))
        overall_acc = np.zeros(len(df_s))
        c_idx_arr = np.zeros(len(df_s), dtype=int)

        orig_pos = {orig: i for i, orig in enumerate(df.index)}
        out_rows = np.zeros((len(df), 3 + len(concept_to_idx)), dtype=float)

        for sid, grp in df_s.groupby("student_id"):
            c_succ: Dict[str, int] = {}
            c_fail: Dict[str, int] = {}
            tot_c = 0
            tot_n = 0
            for orig_i, row in grp.iterrows():
                cid = row["concept_id"]
                s_cnt = c_succ.get(cid, 0)
                f_cnt = c_fail.get(cid, 0)
                pos = orig_pos[orig_i]
                out_rows[pos, 0] = math.log1p(s_cnt)
                out_rows[pos, 1] = math.log1p(f_cnt)
                out_rows[pos, 2] = (tot_c / tot_n) if tot_n > 0 else 0.55
                if cid in concept_to_idx:
                    out_rows[pos, 3 + concept_to_idx[cid]] = 1.0

                obs = int(row["correct"])
                if obs == 1:
                    c_succ[cid] = s_cnt + 1
                    tot_c += 1
                else:
                    c_fail[cid] = f_cnt + 1
                tot_n += 1

        return out_rows

    def fit(self, df_train: pd.DataFrame) -> None:
        concepts = sorted(df_train["concept_id"].unique())
        self.concept_to_idx = {c: i for i, c in enumerate(concepts)}
        X = self._build_features(df_train, self.concept_to_idx)
        y = df_train["correct"].values
        self.clf.fit(X, y)

    def predict_proba(self, df_test: pd.DataFrame) -> np.ndarray:
        X = self._build_features(df_test, self.concept_to_idx)
        return self.clf.predict_proba(X)[:, 1]


class _DKTNet(nn.Module):
    def __init__(self, num_concepts: int, embed_dim: int = 32, hidden_dim: int = 48):
        super().__init__()
        self.num_concepts = num_concepts
        # Input token = concept_id * 2 + prev_correct (0..2*C-1), plus 0 for start
        self.emb = nn.Embedding(num_concepts * 2 + 1, embed_dim)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, batch_first=True)
        self.out = nn.Linear(hidden_dim, num_concepts)

    def forward(self, x_seq: torch.Tensor) -> torch.Tensor:
        e = self.emb(x_seq)
        h, _ = self.lstm(e)
        return torch.sigmoid(self.out(h))


class DKTModel:
    """
    Deep Knowledge Tracing (LSTM) over student interaction sequences.
    """

    def __init__(self, epochs: int = 6, lr: float = 0.015):
        self.epochs = epochs
        self.lr = lr
        self.concept_to_idx: Dict[str, int] = {}
        self.model: _DKTNet | None = None

    def _encode_sequences(self, df: pd.DataFrame) -> Tuple[List[torch.Tensor], List[torch.Tensor], List[torch.Tensor], List[List[int]]]:
        x_list, target_c_list, y_list, orig_idx_list = [], [], [], []
        df_s = df.sort_values(["student_id", "attempt_idx"])
        for sid, grp in df_s.groupby("student_id"):
            c_indices = [self.concept_to_idx.get(c, 0) for c in grp["concept_id"]]
            y_vals = [float(v) for v in grp["correct"]]
            if len(c_indices) < 2:
                continue
            # Shift right: step t sees token from (c_{t-1}, y_{t-1}) and predicts y_t for c_t
            tokens = [self.num_concepts * 2]  # SOS token
            for c_i, y_v in zip(c_indices[:-1], y_vals[:-1]):
                tokens.append(c_i * 2 + int(y_v))
            x_list.append(torch.tensor(tokens, dtype=torch.long))
            target_c_list.append(torch.tensor(c_indices, dtype=torch.long))
            y_list.append(torch.tensor(y_vals, dtype=torch.float32))
            orig_idx_list.append(list(grp.index))
        return x_list, target_c_list, y_list, orig_idx_list

    def fit(self, df_train: pd.DataFrame) -> None:
        torch.manual_seed(RANDOM_SEED)
        concepts = sorted(df_train["concept_id"].unique())
        self.concept_to_idx = {c: i for i, c in enumerate(concepts)}
        self.num_concepts = len(concepts)
        self.model = _DKTNet(self.num_concepts)
        opt = torch.optim.Adam(self.model.parameters(), lr=self.lr)
        bce = nn.BCELoss()

        x_list, tc_list, y_list, _ = self._encode_sequences(df_train)
        # Pad batch to max length
        max_len = max(len(x) for x in x_list)
        B = len(x_list)
        X_pad = torch.zeros((B, max_len), dtype=torch.long)
        TC_pad = torch.zeros((B, max_len), dtype=torch.long)
        Y_pad = torch.zeros((B, max_len), dtype=torch.float32)
        Mask = torch.zeros((B, max_len), dtype=torch.float32)

        for i, (x, tc, y) in enumerate(zip(x_list, tc_list, y_list)):
            L = len(x)
            X_pad[i, :L] = x
            TC_pad[i, :L] = tc
            Y_pad[i, :L] = y
            Mask[i, :L] = 1.0

        self.model.train()
        for _ in range(self.epochs):
            # Mini-batch SGD
            perm = torch.randperm(B)
            for start in range(0, B, 128):
                idx = perm[start : start + 128]
                opt.zero_grad()
                probs_all = self.model(X_pad[idx])
                pred_c = probs_all.gather(2, TC_pad[idx].unsqueeze(-1)).squeeze(-1)
                loss_mat = nn.functional.binary_cross_entropy(pred_c, Y_pad[idx], reduction="none")
                loss = (loss_mat * Mask[idx]).sum() / Mask[idx].sum()
                loss.backward()
                opt.step()

    def predict_proba(self, df_test: pd.DataFrame) -> np.ndarray:
        assert self.model is not None
        self.model.eval()
        preds = np.full(len(df_test), 0.5, dtype=float)
        orig_pos = {orig: i for i, orig in enumerate(df_test.index)}
        x_list, tc_list, _, orig_idx_list = self._encode_sequences(df_test)

        with torch.no_grad():
            for x, tc, origs in zip(x_list, tc_list, orig_idx_list):
                probs_all = self.model(x.unsqueeze(0)).squeeze(0)
                p = probs_all.gather(1, tc.unsqueeze(-1)).squeeze(-1).numpy()
                for orig_i, val in zip(origs, p):
                    preds[orig_pos[orig_i]] = float(np.clip(val, 0.01, 0.99))
        return preds


def run_kt_benchmark() -> Dict[str, Any]:
    df = pd.read_csv(LEARNER_DATA_DIR / "interactions.csv")

    # Strict student-level train/test split (80% train students, 20% unseen test students)
    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=RANDOM_SEED)
    train_idx, test_idx = next(gss.split(df, df["correct"], groups=df["student_id"]))
    df_train = df.iloc[train_idx].copy()
    df_test = df.iloc[test_idx].copy()
    y_true = df_test["correct"].values

    models = [
        ("Baseline (Concept Prior)", BaselineKT()),
        ("BKT (Bayesian Knowledge Tracing)", BKTModel()),
        ("PFA (Performance Factor Analysis)", PFAModel()),
        ("DKT (PyTorch LSTM)", DKTModel(epochs=8)),
    ]

    results = []
    for name, mdl in models:
        mdl.fit(df_train)
        y_prob = mdl.predict_proba(df_test)
        y_pred = (y_prob >= 0.5).astype(int)
        results.append({
            "model": name,
            "auc": round(float(roc_auc_score(y_true, y_prob)), 4),
            "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
            "rmse": round(float(root_mean_squared_error(y_true, y_prob)), 4),
        })

    payload = {
        "split_strategy": "GroupShuffleSplit by student_id (80/20 zero-leakage)",
        "train_students": int(df_train["student_id"].nunique()),
        "test_students": int(df_test["student_id"].nunique()),
        "test_interactions": int(len(df_test)),
        "models": results,
    }
    with open(RESULTS_DIR / "day2_kt_comparison.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return payload
