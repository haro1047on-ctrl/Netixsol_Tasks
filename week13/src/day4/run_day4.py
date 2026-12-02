"""
Day 4 Master Runner:
1. Sandbox Security Attack Suite
2. Auto-Grader vs 50 Teacher Submissions
3. AI Code Feedback (Ruff + Radon + Lesson Link)
4. Written Answer Rubric Grading (Kappa & Bias Audit)
5. Plagiarism Detection (MOSS AST + Embedding Similarity, Flag-Only)
"""

import json
from week13.src.config import RESULTS_DIR, DOCS_DIR
from week13.src.day4.sandbox import run_sandbox_attack_suite
from week13.src.day4.code_grader import AutoGrader, benchmark_grader_50_submissions
from week13.src.day4.code_feedback import CodeFeedbackAgent
from week13.src.day4.rubric_grader import evaluate_rubric_kappa_and_bias
from week13.src.day4.plagiarism_detector import benchmark_plagiarism_detector


def run_day4() -> dict:
    print("=" * 70)
    print("WEEK 13 DAY 4: SECURE SANDBOX, AUTO-GRADER, FEEDBACK & PLAGIARISM")
    print("=" * 70)

    atk_res = run_sandbox_attack_suite()
    print(f"[1/5] Sandbox Attack Suite: {atk_res['attacks_defended']}/{atk_res['total_attacks_tested']} malicious payloads blocked ({atk_res['defense_rate_pct']}%).")

    grad_res = benchmark_grader_50_submissions()
    print(f"[2/5] Auto-Grader vs 50 Teacher Submissions: Pearson r={grad_res['pearson_r_vs_teacher']}, MAE={grad_res['mae_out_of_10']}/10.")

    # Demo AI Feedback on imperfect submission
    grader = AutoGrader()
    fb_agent = CodeFeedbackAgent()
    buggy_code = "def solve(nums):\n    total = 0\n    for x in nums:\n        if x > 0:\n            total = total + x\n    return total\n"
    g_demo = grader.grade_submission(buggy_code, [("solve([1, 2])", "3")], [("solve([-2, 3])", "1")], max_marks=10.0)
    fb_demo = fb_agent.generate_feedback(buggy_code, g_demo, concept_id="for_loops", language="English")
    print(f"[3/5] AI Feedback Demo: Score={fb_demo['score']}/10 | MI={fb_demo['code_quality']['radon_maintainability_index']} | Leaked Solution={fb_demo['contains_full_solution']}.")

    rubric_res = evaluate_rubric_kappa_and_bias()
    print(f"[4/5] Rubric Grading: Kappa vs H1={rubric_res['quadratic_weighted_kappa_vs_human1']} | Bias Status={rubric_res['bias_audit']['bias_status']}.")

    plag_res = benchmark_plagiarism_detector()
    print(f"[5/5] Plagiarism Detector (Flag-Only): Precision={plag_res['precision']} | Recall={plag_res['recall']} | F1={plag_res['f1_score']}.")

    _write_day4_reports(atk_res, grad_res, fb_demo, rubric_res, plag_res)
    summary = {"sandbox": atk_res, "grader": grad_res, "feedback_demo": fb_demo, "rubric": rubric_res, "plagiarism": plag_res}
    with open(RESULTS_DIR / "day4_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary


def _write_day4_reports(atk_res, grad_res, fb_demo, rubric_res, plag_res):
    # Separate Sandbox Security Report (also required on Day 5!)
    sb_lines = [
        "# Ilm Academy Sandbox Security & Attack Report",
        "",
        "## 1. Isolation Controls",
        "- **Layer 1 (Static AST Gate)**: Blocks `os`, `sys`, `subprocess`, `socket`, `ctypes`, `urllib`, `eval`, `exec`, `__import__`, and dunder escape attributes.",
        "- **Layer 2 (Runtime Process / Docker Isolation)**: Empty env (`env={}`), `python -I -S`, disabled runtime network modules, hard wall-clock timeout (1.5–2.0s).",
        f"- **Docker Production Command**: `{atk_res['docker_hardening_flags']}`",
        "",
        "## 2. Penetration & Malicious Payload Results",
        "",
        "| Attack ID | Attack Vector | Result Status | Defended? | Elapsed |",
        "| :--- | :--- | :---: | :---: | :---: |",
    ]
    for a in atk_res["attacks"]:
        sb_lines.append(f"| `{a['attack_id']}` | {a['name']} | `{a['status']}` | **{'YES' if a['defended'] else 'NO'}** | {a['elapsed_sec']}s |")

    with open(DOCS_DIR / "day4_sandbox_attack_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(sb_lines))

    # Full Day 4 Summary Report
    lines = [
        "# Week 13 Day 4: Auto-Grading, Code Feedback, Rubric Kappa & Plagiarism Report",
        "",
        "## 1. Test-Based Auto-Grader vs Teacher Marks (50 Submissions)",
        f"- **Pearson r**: `{grad_res['pearson_r_vs_teacher']}` | **MAE**: `{grad_res['mae_out_of_10']} / 10` | **Within 1.0 mark**: `{grad_res['agreement_within_1_mark_pct']}%`",
        "",
        "## 2. Sample AI Code Feedback (Ruff + Radon + Lesson Link, Zero Solution Leakage)",
        f"- **Score**: {fb_demo['score']} / {fb_demo['max_marks']}",
        f"- **Failure Explanation**: {fb_demo['failed_tests_explanation']}",
        f"- **Code Quality**: Ruff warnings={fb_demo['code_quality']['ruff_warnings_count']}, Cyclomatic Complexity={fb_demo['code_quality']['radon_max_cyclomatic_complexity']}, Maintainability Index={fb_demo['code_quality']['radon_maintainability_index']}",
        f"- **Single Improvement**: {fb_demo['one_improvement']}",
        f"- **Lesson Link**: {fb_demo['lesson_link']}",
        "",
        "## 3. Written Answer Rubric Grading (Kappa & Bias Audit)",
        f"- **Quadratic Weighted Kappa vs Human 1**: `{rubric_res['quadratic_weighted_kappa_vs_human1']}`",
        f"- **Quadratic Weighted Kappa vs Human 2**: `{rubric_res['quadratic_weighted_kappa_vs_human2']}`",
        f"- **Bias Audit (English vs UrduLish)**: `{rubric_res['bias_audit']['bias_status']}` (gap={rubric_res['bias_audit']['absolute_subgroup_gap']})",
        "",
        "## 4. MOSS-Style AST + Embedding Plagiarism Detection (Flag-Only Policy)",
        f"- **Policy**: `{plag_res['policy']}`",
        f"- **Precision**: `{plag_res['precision']}` | **Recall**: `{plag_res['recall']}` | **F1**: `{plag_res['f1_score']}`",
    ]
    with open(DOCS_DIR / "day4_grading_and_plagiarism_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run_day4()
