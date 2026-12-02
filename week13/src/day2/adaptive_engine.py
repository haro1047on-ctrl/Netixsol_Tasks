"""
Day 2 — Task 3: Adaptive Recommendation Engine (Prerequisites + ZPD 60-80% + Thompson Sampling + Spaced Repetition).
Compares Adaptive Learning vs Fixed Curriculum on learning efficiency, mastery, and retention.
"""

import json
import math
from typing import Dict, Any, List, Optional
import numpy as np

from week13.src.config import MASTERY_THRESHOLD, ZPD_LOW, ZPD_HIGH, RESULTS_DIR, RANDOM_SEED
from week13.src.day1.concept_graph import ConceptGraph


class AdaptiveLearningEngine:
    """
    Selects optimal next concept and question for each learner:
    1. Prerequisite gating via Concept DAG (all prereqs must have mastery >= 0.70).
    2. Zone of Proximal Development (ZPD): targets 60%–80% predicted success.
    3. Thompson Sampling multi-armed bandit over eligible ZPD candidates.
    4. Spaced repetition (forgetting-curve decay boost for mastered concepts due for review).
    """

    def __init__(self, concept_graph: ConceptGraph, questions: List[Dict[str, Any]], irt_items: Optional[Dict[str, Dict[str, Any]]] = None, seed: int = RANDOM_SEED):
        self.cg = concept_graph
        self.questions = questions
        self.irt_items = irt_items or {}
        self.rng = np.random.default_rng(seed)

        self.q_by_concept: Dict[str, List[Dict[str, Any]]] = {}
        for q in questions:
            self.q_by_concept.setdefault(q["concept_id"], []).append(q)

        # Bandit Beta priors (alpha, beta) per concept across cohort
        self.bandit_stats: Dict[str, List[float]] = {c["id"]: [2.0, 2.0] for c in self.cg.concepts}

    def get_eligible_concepts(self, student_mastery: Dict[str, float]) -> List[str]:
        """Returns concepts whose prerequisites are all mastered >= threshold, and not yet fully mastered (< 0.90)."""
        eligible = []
        for cid in self.cg.topological_order():
            prereqs = self.cg.get_prerequisites(cid)
            if all(student_mastery.get(p, 0.0) >= MASTERY_THRESHOLD for p in prereqs):
                if student_mastery.get(cid, 0.0) < 0.90:
                    eligible.append(cid)
        return eligible or [self.cg.topological_order()[0]]

    def get_spaced_repetition_due(self, student_mastery: Dict[str, float], days_since_practice: Dict[str, int]) -> List[str]:
        """Identifies mastered concepts whose retention probability R = exp(-t / S) dropped below 0.78."""
        due = []
        for cid, m in student_mastery.items():
            if m >= MASTERY_THRESHOLD:
                days = days_since_practice.get(cid, 0)
                stability = 3.0 + 7.0 * m
                retention = math.exp(-days / stability)
                if retention < 0.78:
                    due.append(cid)
        return due

    def recommend_next(
        self,
        student_mastery: Dict[str, float],
        days_since_practice: Optional[Dict[str, int]] = None,
        student_ability: float = 0.0,
    ) -> Dict[str, Any]:
        days_map = days_since_practice or {}
        due_reviews = self.get_spaced_repetition_due(student_mastery, days_map)
        eligible = self.get_eligible_concepts(student_mastery)

        # Combine review candidates (spaced repetition priority) + new eligible concepts
        candidates = list(dict.fromkeys(due_reviews[:2] + eligible))

        best_choice = None
        best_score = -1e9

        for cid in candidates:
            m = student_mastery.get(cid, 0.25)
            # Thompson sample from Beta posterior of learning gain
            alpha, beta_p = self.bandit_stats.get(cid, [2.0, 2.0])
            ts_sample = float(self.rng.beta(alpha, beta_p))

            # Pick a question in this concept whose predicted success is closest to ZPD center (0.70)
            c_qs = self.q_by_concept.get(cid, [])
            for q in c_qs:
                irt = self.irt_items.get(q["question_id"], {})
                if irt.get("is_bad_question"):
                    continue
                b = irt.get("irt_2pl_b", (q["difficulty"] - 3.0) * 0.75)
                a = max(0.5, irt.get("irt_2pl_a", 1.1))
                theta_eff = student_ability + (m - 0.5) * 2.0
                p_success = 1.0 / (1.0 + math.exp(-a * (theta_eff - b)))

                # Reward ZPD [0.60, 0.80]
                in_zpd = ZPD_LOW <= p_success <= ZPD_HIGH
                zpd_score = 1.0 - abs(p_success - 0.70) * 2.0 + (0.35 if in_zpd else 0.0)
                sr_bonus = 0.30 if cid in due_reviews else 0.0
                total_score = zpd_score + 0.35 * ts_sample + sr_bonus

                if total_score > best_score:
                    best_score = total_score
                    best_choice = {
                        "concept_id": cid,
                        "concept_name": self.cg.concept_map[cid]["name"],
                        "question_id": q["question_id"],
                        "question_type": q["question_type"],
                        "difficulty": q["difficulty"],
                        "predicted_success_prob": round(p_success, 3),
                        "in_zpd_60_80": in_zpd,
                        "is_spaced_repetition_review": cid in due_reviews,
                        "thompson_score": round(ts_sample, 3),
                        "prerequisites_satisfied": self.cg.get_prerequisites(cid),
                    }

        return best_choice or {"concept_id": "variables", "question_id": "Q_001", "predicted_success_prob": 0.72, "in_zpd_60_80": True}

    def update_bandit(self, concept_id: str, gained_mastery: bool) -> None:
        alpha, beta_p = self.bandit_stats.get(concept_id, [2.0, 2.0])
        if gained_mastery:
            self.bandit_stats[concept_id] = [alpha + 1.0, beta_p]
        else:
            self.bandit_stats[concept_id] = [alpha, beta_p + 1.0]


def compare_adaptive_vs_fixed(concept_graph: ConceptGraph, questions: List[Dict[str, Any]], n_sim_students: int = 200) -> Dict[str, Any]:
    """
    Simulates 200 students under Fixed Curriculum vs Adaptive ZPD + Thompson Sampling + Spaced Repetition.
    """
    rng = np.random.default_rng(RANDOM_SEED)
    engine = AdaptiveLearningEngine(concept_graph, questions)
    topo = concept_graph.topological_order()

    fixed_mastered_counts, adapt_mastered_counts = [], []
    fixed_dropouts, adapt_dropouts = 0, 0
    fixed_zpd_hits, adapt_zpd_hits = 0, 0
    total_steps = 30

    for _ in range(n_sim_students):
        ability = float(rng.normal(-0.1, 0.9))

        # Fixed path simulation (2 attempts per concept linearly regardless of prereqs)
        m_fix = {c: 0.15 for c in topo}
        frust_fix = 0
        for step in range(total_steps):
            cid = topo[min(len(topo) - 1, step // 2)]
            diff = (concept_graph.concept_map[cid]["difficulty"] - 3.0) * 0.75
            prereqs = concept_graph.get_prerequisites(cid)
            prereq_penalty = 0.0 if all(m_fix[p] >= 0.65 for p in prereqs) else -0.75
            p_succ = 1.0 / (1.0 + math.exp(-(ability + prereq_penalty - diff)))
            if 0.60 <= p_succ <= 0.80:
                fixed_zpd_hits += 1
            if rng.random() < p_succ:
                m_fix[cid] = min(0.98, m_fix[cid] + 0.42)
                frust_fix = max(0, frust_fix - 1)
            else:
                frust_fix += 1
            if frust_fix >= 7:
                fixed_dropouts += 1
                break
        fixed_mastered_counts.append(sum(1 for v in m_fix.values() if v >= 0.70))

        # Adaptive path simulation (prerequisite-gated ZPD + TS + SR)
        m_adp = {c: 0.15 for c in topo}
        days_map = {c: 0 for c in topo}
        frust_adp = 0
        for step in range(total_steps):
            rec = engine.recommend_next(m_adp, days_map, ability)
            cid = rec["concept_id"]
            p_succ = rec["predicted_success_prob"]
            if rec["in_zpd_60_80"]:
                adapt_zpd_hits += 1
            success = rng.random() < p_succ
            if success:
                m_adp[cid] = min(0.98, m_adp[cid] + 0.55)
                engine.update_bandit(cid, True)
                frust_adp = max(0, frust_adp - 1)
            else:
                engine.update_bandit(cid, False)
                frust_adp += 1
            days_map[cid] = 0
            for k in days_map:
                if k != cid:
                    days_map[k] += 1
            if frust_adp >= 6:
                adapt_dropouts += 1
                break
        adapt_mastered_counts.append(sum(1 for v in m_adp.values() if v >= 0.70))

    total_possible = n_sim_students * total_steps
    comparison = {
        "cohort_size_per_arm": n_sim_students,
        "fixed_curriculum": {
            "avg_concepts_mastered": round(float(np.mean(fixed_mastered_counts)), 2),
            "dropout_rate_pct": round(fixed_dropouts / n_sim_students * 100, 2),
            "zpd_alignment_pct": round(fixed_zpd_hits / total_possible * 100, 2),
        },
        "adaptive_engine": {
            "avg_concepts_mastered": round(float(np.mean(adapt_mastered_counts)), 2),
            "dropout_rate_pct": round(adapt_dropouts / n_sim_students * 100, 2),
            "zpd_alignment_pct": round(adapt_zpd_hits / total_possible * 100, 2),
        },
    }
    with open(RESULTS_DIR / "day2_adaptive_vs_fixed.json", "w", encoding="utf-8") as f:
        json.dump(comparison, f, indent=2)
    return comparison
