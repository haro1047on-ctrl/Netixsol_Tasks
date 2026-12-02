"""
Day 1 — Task 4: Learner Data & 1,000-Student Simulator (ASSISTments / EdNet Schema).
Simulates 1,000 students with latent ability, speed, slip, guess, and dropout parameters.
Includes named personas (Ali, Sara, Bilal, Ayesha) and reproduces Ilm Academy's ~45% Week-4 dropout on a fixed path.
"""

import json
import math
from pathlib import Path
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd

from week13.src.config import LEARNER_DATA_DIR, RANDOM_SEED
from week13.src.day1.concept_graph import CONCEPTS_SPEC


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, x))))


def simulate_learners(
    questions: List[Dict[str, Any]],
    num_students: int = 1000,
    seed: int = RANDOM_SEED,
) -> Dict[str, Any]:
    """
    Simulates 1,000 students on Ilm Academy's fixed curriculum across Weeks 1-8.
    Schema aligns with ASSISTments / EdNet interaction logs:
    [student_id, persona_name, cohort, timestamp, week, attempt_idx, concept_id,
     question_id, correct, response_time_sec, hint_used, video_watch_pct, dropped_out]
    """
    rng = np.random.default_rng(seed)

    # Group questions by week & concept
    q_by_concept: Dict[str, List[Dict[str, Any]]] = {}
    for q in questions:
        q_by_concept.setdefault(q["concept_id"], []).append(q)

    # Assign 2PL true item parameters for realistic IRT calibration
    item_params: Dict[str, Tuple[float, float]] = {}
    for q in questions:
        # True difficulty b in [-2.0, +2.0] correlated with tagged difficulty 1..5
        b = (q["difficulty"] - 3.0) * 0.75 + float(rng.normal(0, 0.25))
        # Discrimination a in [0.5, 2.2]; inject ~6% intentionally weak/bad questions for Day 2/3 detection
        if hash(q["question_id"]) % 18 == 0:
            a = float(rng.uniform(-0.15, 0.18))  # bad / non-discriminating item
        else:
            a = float(rng.uniform(0.75, 2.1))
        item_params[q["question_id"]] = (round(a, 3), round(b, 3))

    named_personas = {
        "STU_0001": {"name": "Ali", "ability": 0.45, "speed": 1.0, "slip": 0.08, "guess": 0.15, "loop_boost": 1.3, "func_penalty": -1.4, "dropout_prone": False},
        "STU_0002": {"name": "Sara", "ability": 0.85, "speed": 2.1, "slip": 0.30, "guess": 0.20, "loop_boost": 0.0, "func_penalty": 0.0, "dropout_prone": False},
        "STU_0003": {"name": "Bilal", "ability": -1.25, "speed": 0.65, "slip": 0.15, "guess": 0.18, "loop_boost": 0.0, "func_penalty": 0.0, "dropout_prone": True},
        "STU_0004": {"name": "Ayesha", "ability": 1.40, "speed": 1.25, "slip": 0.04, "guess": 0.12, "loop_boost": 0.0, "func_penalty": 0.0, "dropout_prone": False},
    }

    student_profiles: List[Dict[str, Any]] = []
    interactions: List[Dict[str, Any]] = []
    base_ts = 1767225600  # 2026-01-01 baseline epoch

    concepts_by_week: Dict[int, List[Dict[str, Any]]] = {}
    for c in CONCEPTS_SPEC:
        concepts_by_week.setdefault(c["week"], []).append(c)

    for s_idx in range(1, num_students + 1):
        sid = f"STU_{s_idx:04d}"
        if sid in named_personas:
            p = named_personas[sid]
            pname = p["name"]
            ability = p["ability"]
            speed = p["speed"]
            slip = p["slip"]
            guess = p["guess"]
            loop_boost = p["loop_boost"]
            func_penalty = p["func_penalty"]
            engagement = 0.85 if not p["dropout_prone"] else 0.32
        else:
            pname = f"Student_{s_idx:04d}"
            ability = float(rng.normal(0.0, 1.05))
            speed = float(np.clip(rng.normal(1.0, 0.35), 0.4, 2.5))
            slip = float(np.clip(rng.beta(2, 14), 0.02, 0.35))
            guess = float(np.clip(rng.beta(2, 10), 0.05, 0.30))
            loop_boost = 0.0
            func_penalty = 0.0
            engagement = float(np.clip(rng.beta(2.4, 2.0), 0.10, 0.99))

        dropped_out = False
        dropout_week = None
        student_concept_practice: Dict[str, int] = {}
        attempt_counter = 0
        cum_failures = 0
        recent_acc = 1.0

        # Simulate fixed curriculum Weeks 1-8
        for week in range(1, 9):
            if dropped_out:
                break

            week_concepts = concepts_by_week.get(week, [])
            # Fixed curriculum forces hard Week 3/4 concepts without checking prerequisite mastery!
            week_corrects = []
            for c in week_concepts:
                cid = c["id"]
                c_qs = q_by_concept.get(cid, [])
                # 1-2 attempts per concept per week
                chosen_qs = rng.choice(c_qs, size=min(2, len(c_qs)), replace=False)
                for q in chosen_qs:
                    attempt_counter += 1
                    prior_p = student_concept_practice.get(cid, 0)
                    a, b = item_params[q["question_id"]]

                    # Effective theta with learning gain from practice and persona modifiers
                    eff_theta = ability + 0.25 * math.log1p(prior_p)
                    if "loop" in cid:
                        eff_theta += loop_boost
                    if "function" in cid or cid in ("recursion", "scope_closures", "parameters_args"):
                        eff_theta += func_penalty

                    # Prerequisite penalty on fixed curriculum if weak earlier
                    if week >= 3 and ability < -0.3:
                        eff_theta -= 0.45

                    # 2PL + slip/guess response probability
                    p_master = sigmoid(abs(a) * (eff_theta - b))
                    p_correct = guess + (1.0 - guess - slip) * p_master
                    p_correct = float(np.clip(p_correct, 0.02, 0.98))

                    is_correct = int(rng.random() < p_correct)
                    week_corrects.append(is_correct)
                    if is_correct == 0:
                        cum_failures += 1

                    student_concept_practice[cid] = prior_p + 1

                    base_rt = 28.0 if q["question_type"] == "mcq" else (65.0 if q["question_type"] == "short_answer" else 135.0)
                    rt = float(np.clip((base_rt / speed) * rng.uniform(0.65, 1.45), 4.0, 600.0))
                    hint_used = int((is_correct == 0 and rng.random() < 0.45) or rng.random() < 0.10)
                    video_watch = float(np.clip(engagement * rng.uniform(0.6, 1.1), 0.05, 1.0))

                    interactions.append({
                        "student_id": sid,
                        "persona_name": pname,
                        "timestamp": base_ts + week * 604800 + attempt_counter * 180,
                        "week": week,
                        "attempt_idx": attempt_counter,
                        "concept_id": cid,
                        "question_id": q["question_id"],
                        "question_type": q["question_type"],
                        "correct": is_correct,
                        "response_time_sec": round(rt, 1),
                        "hint_used": hint_used,
                        "video_watch_pct": round(video_watch, 3),
                        "dropped_out": 0,
                    })

            if week_corrects:
                recent_acc = float(np.mean(week_corrects))

            # Dropout trigger calibrated so ~45% drop out before/by Week 4 on fixed path
            if sid not in named_personas or named_personas[sid].get("dropout_prone"):
                week_spike = 0.21 if week in (2, 3, 4) else 0.03
                dropout_logit = -2.40 + 2.0 * (1.0 - engagement) + 1.8 * (1.0 - recent_acc) + (0.85 if week in (3, 4) else -0.8)
                p_drop = sigmoid(dropout_logit) * (0.35 if week <= 4 else 0.06) + (week_spike * max(0.0, 0.62 - recent_acc))
                if sid == "STU_0003" and week == 3:
                    p_drop = 0.95
                if rng.random() < min(0.62, p_drop) and week <= 7:
                    dropped_out = True
                    dropout_week = week

        # Mark dropout flag on student's final interaction and record profile
        if dropped_out and interactions:
            for idx_rev in range(len(interactions) - 1, -1, -1):
                if interactions[idx_rev]["student_id"] == sid:
                    interactions[idx_rev]["dropped_out"] = 1
                    break

        student_profiles.append({
            "student_id": sid,
            "persona_name": pname,
            "ability": round(ability, 3),
            "speed": round(speed, 3),
            "slip": round(slip, 3),
            "guess": round(guess, 3),
            "engagement": round(engagement, 3),
            "dropped_out": int(dropped_out),
            "dropout_week": dropout_week,
            "total_attempts": attempt_counter,
        })

    df_inter = pd.DataFrame(interactions)
    df_students = pd.DataFrame(student_profiles)

    inter_path = LEARNER_DATA_DIR / "interactions.csv"
    students_path = LEARNER_DATA_DIR / "students.csv"
    params_path = LEARNER_DATA_DIR / "true_item_params.json"

    df_inter.to_csv(inter_path, index=False)
    df_students.to_csv(students_path, index=False)
    with open(params_path, "w", encoding="utf-8") as f:
        json.dump(item_params, f, indent=2)

    pre_week4_dropouts = int(((df_students["dropped_out"] == 1) & (df_students["dropout_week"] <= 4)).sum())
    return {
        "num_students": num_students,
        "total_interactions": len(df_inter),
        "overall_dropout_rate": round(float(df_students["dropped_out"].mean()), 4),
        "pre_week4_dropout_rate": round(pre_week4_dropouts / num_students, 4),
        "interactions_file": str(inter_path),
        "students_file": str(students_path),
    }
