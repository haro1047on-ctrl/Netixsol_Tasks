"""
Day 2 Master Runner:
1. Knowledge Tracing Benchmark (Baseline, BKT, PFA, DKT) on student-level split
2. Student Mastery & 1PL/2PL IRT Calibration + Bad Question Detection
3. Adaptive Engine (ZPD 60-80% + Prerequisites + Thompson Sampling + Spaced Repetition) vs Fixed Curriculum
4. Personalised Learning Paths (Ali, Sara, Bilal, Ayesha) with UrduLish motivation
5. LightGBM Dropout Early-Warning Model + PR-AUC + SHAP + Risk Actions
"""

import json
import pandas as pd

from week13.src.config import DATA_DIR, LEARNER_DATA_DIR, RESULTS_DIR, DOCS_DIR
from week13.src.day1.concept_graph import ConceptGraph
from week13.src.day2.knowledge_tracing import run_kt_benchmark
from week13.src.day2.irt_and_mastery import compute_student_concept_mastery, fit_irt_1pl_and_2pl
from week13.src.day2.adaptive_engine import AdaptiveLearningEngine, compare_adaptive_vs_fixed
from week13.src.day2.learning_path import LearningPathGenerator
from week13.src.day2.dropout_model import train_and_evaluate_dropout_model


def run_day2() -> dict:
    print("=" * 70)
    print("WEEK 13 DAY 2: KNOWLEDGE TRACING, IRT, ADAPTIVE ENGINE & DROPOUT")
    print("=" * 70)

    df_inter = pd.read_csv(LEARNER_DATA_DIR / "interactions.csv")
    df_students = pd.read_csv(LEARNER_DATA_DIR / "students.csv")
    with open(DATA_DIR / "question_bank.json", "r", encoding="utf-8") as f:
        questions = json.load(f)

    cg = ConceptGraph()

    # 1. Knowledge Tracing
    kt_res = run_kt_benchmark()
    print("[1/5] Knowledge Tracing Benchmark:")
    for m in kt_res["models"]:
        print(f"  - {m['model']:35s} | AUC={m['auc']:.4f} | Acc={m['accuracy']:.4f} | RMSE={m['rmse']:.4f}")

    # 2. Mastery & IRT
    mastery_all = compute_student_concept_mastery(df_inter)
    irt_res = fit_irt_1pl_and_2pl(df_inter)
    print(f"[2/5] IRT calibrated {irt_res['total_items_calibrated']} items; detected {irt_res['bad_questions_count']} weak/bad questions.")

    # 3. Adaptive vs Fixed
    irt_lookup = {item["question_id"]: item for item in irt_res["items"]}
    comp_res = compare_adaptive_vs_fixed(cg, questions, n_sim_students=200)
    print(
        f"[3/5] Adaptive vs Fixed: Mastery {comp_res['fixed_curriculum']['avg_concepts_mastered']} -> "
        f"{comp_res['adaptive_engine']['avg_concepts_mastered']} | Dropout {comp_res['fixed_curriculum']['dropout_rate_pct']}% -> "
        f"{comp_res['adaptive_engine']['dropout_rate_pct']}%"
    )

    # 4. Learning Paths for Ali, Sara, Bilal, Ayesha
    engine = AdaptiveLearningEngine(cg, questions, irt_items=irt_lookup)
    lp_gen = LearningPathGenerator(cg, engine)
    persona_paths = {}
    for _, row in df_students.head(4).iterrows():
        sid = row["student_id"]
        path_obj = lp_gen.build_path(
            student_id=sid,
            student_name=row["persona_name"],
            student_mastery=mastery_all.get(sid, {}),
            student_ability=float(row["ability"]),
            slip_rate=float(row["slip"]),
            steps=4,
        )
        persona_paths[row["persona_name"]] = path_obj
    with open(RESULTS_DIR / "day2_learning_paths_demo.json", "w", encoding="utf-8") as f:
        json.dump(persona_paths, f, indent=2, ensure_ascii=False)
    print(f"[4/5] Generated personalised UrduLish learning paths for {list(persona_paths.keys())}.")

    # 5. Dropout Early-Warning Model
    drop_res = train_and_evaluate_dropout_model()
    print(f"[5/5] LightGBM Dropout Model: PR-AUC={drop_res['pr_auc']:.4f} | ROC-AUC={drop_res['roc_auc']:.4f} | F1={drop_res['f1_score']:.4f}")

    # Export Markdown report
    _write_day2_report(kt_res, irt_res, comp_res, persona_paths, drop_res)
    summary = {"kt": kt_res, "irt_bad_questions": irt_res["bad_questions_count"], "adaptive_vs_fixed": comp_res, "dropout": drop_res}
    with open(RESULTS_DIR / "day2_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary


def _write_day2_report(kt_res, irt_res, comp_res, persona_paths, drop_res):
    lines = [
        "# Week 13 Day 2: Knowledge Tracing, IRT, Adaptive Engine & Dropout Report",
        "",
        "## 1. Knowledge Tracing Model Comparison (Student-Level 80/20 Split)",
        "",
        "| Model | ROC-AUC | Accuracy | RMSE |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for m in kt_res["models"]:
        lines.append(f"| **{m['model']}** | `{m['auc']}` | `{m['accuracy']}` | `{m['rmse']}` |")

    lines.extend([
        "",
        "## 2. 1PL / 2PL IRT Calibration & Bad Question Detection",
        f"- **Items Calibrated**: {irt_res['total_items_calibrated']}",
        f"- **Flagged Weak/Bad Questions**: {irt_res['bad_questions_count']} (discrimination `a < 0.25` or extreme `|b| > 3.0`)",
        "",
        "## 3. Adaptive Engine (ZPD 60-80% + Thompson Sampling + Spaced Repetition) vs Fixed Curriculum",
        "",
        "| Strategy | Avg Concepts Mastered | Dropout Rate | ZPD Alignment (60-80%) |",
        "| :--- | :---: | :---: | :---: |",
        f"| Fixed Curriculum | {comp_res['fixed_curriculum']['avg_concepts_mastered']} | {comp_res['fixed_curriculum']['dropout_rate_pct']}% | {comp_res['fixed_curriculum']['zpd_alignment_pct']}% |",
        f"| **Adaptive Engine** | **{comp_res['adaptive_engine']['avg_concepts_mastered']}** | **{comp_res['adaptive_engine']['dropout_rate_pct']}%** | **{comp_res['adaptive_engine']['zpd_alignment_pct']}%** |",
        "",
        "## 4. Personalised UrduLish Learning Paths (Sample Personas)",
    ])
    for pname, pdata in persona_paths.items():
        lines.append(f"### {pname} ({pdata['student_id']}) — Est. {pdata['total_estimated_minutes']} mins")
        lines.append(f"> {pdata['urdulish_motivation']}\n")
        for st in pdata["path"]:
            lines.append(f"- Step {st['step']}: **{st['concept_name']}** (`{st['recommended_question_id']}`, {st['mode']}, Pred Success: {st['predicted_success_pct']}%, ~{st['estimated_minutes']} min)")
        lines.append("")

    lines.extend([
        "## 5. LightGBM Dropout Early-Warning Report",
        f"- **PR-AUC**: `{drop_res['pr_auc']}` | **ROC-AUC**: `{drop_res['roc_auc']}` | **F1**: `{drop_res['f1_score']}`",
        "",
        "### Top Global SHAP Risk Drivers",
    ])
    for feat, imp in drop_res["global_shap_importance"].items():
        lines.append(f"- `{feat}`: mean |SHAP| = `{imp}`")

    lines.extend(["", "### Automated Intervention Playbook"])
    for lvl, act in drop_res["risk_action_playbook"].items():
        lines.append(f"- **{lvl}**: {act}")

    with open(DOCS_DIR / "day2_kt_and_dropout_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run_day2()
