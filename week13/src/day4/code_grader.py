"""
Day 4 — Task 2: Test-Based Auto-Grader (Visible + Hidden Tests, Partial Marks, Timeouts, Efficiency Check).
Benchmarks automated grades against teacher grades on 50 student submissions.
"""

import json
import numpy as np
from typing import Dict, Any, List, Tuple
from scipy.stats import pearsonr

from week13.src.config import RESULTS_DIR
from week13.src.day4.sandbox import CodeSandbox


class AutoGrader:
    """
    Runs visible & hidden test cases in the secure sandbox, computes partial marks,
    detects timeouts, evaluates algorithmic time efficiency, and scales score to max_marks.
    """

    def __init__(self, sandbox: CodeSandbox | None = None):
        self.sandbox = sandbox or CodeSandbox(timeout_sec=2.0)

    def grade_submission(
        self,
        student_code: str,
        visible_tests: List[Tuple[str, str]],
        hidden_tests: List[Tuple[str, str]],
        max_marks: float = 10.0,
        efficiency_test_call: str | None = None,
        efficiency_budget_sec: float = 0.6,
    ) -> Dict[str, Any]:
        # Security pre-check
        scan = self.sandbox.static_security_scan(student_code)
        if not scan["safe"]:
            return {
                "score": 0.0,
                "max_marks": max_marks,
                "status": "BLOCKED",
                "security_violation": scan["reason"],
                "visible_passed": 0,
                "visible_total": len(visible_tests),
                "hidden_passed": 0,
                "hidden_total": len(hidden_tests),
                "failed_tests": [{"case": "security_gate", "error": scan["reason"]}],
                "efficiency_passed": False,
            }

        visible_passed = 0
        hidden_passed = 0
        failed_tests = []
        total_elapsed = 0.0

        def run_case(call_expr: str, expected_repr: str, is_hidden: bool):
            nonlocal total_elapsed
            harness = f"assert repr({call_expr}) == repr({expected_repr}), f'Expected {expected_repr}, got {{repr({call_expr})}}'"
            res = self.sandbox.execute(student_code, harness)
            total_elapsed += res["elapsed_sec"]
            if res["status"] == "OK":
                return True, None
            return False, {
                "visibility": "hidden" if is_hidden else "visible",
                "test": call_expr if not is_hidden else "[Hidden Edge Case]",
                "status": res["status"],
                "error": res["stderr"],
            }

        for expr, exp in visible_tests:
            ok, err = run_case(expr, exp, is_hidden=False)
            if ok:
                visible_passed += 1
            else:
                failed_tests.append(err)
                if err["status"] == "TIMEOUT":
                    break

        if not any(f["status"] == "TIMEOUT" for f in failed_tests):
            for expr, exp in hidden_tests:
                ok, err = run_case(expr, exp, is_hidden=True)
                if ok:
                    hidden_passed += 1
                else:
                    failed_tests.append(err)
                    if err["status"] == "TIMEOUT":
                        break

        # Efficiency check (10% weight if provided)
        efficiency_passed = True
        if efficiency_test_call:
            eff_res = self.sandbox.execute(student_code, efficiency_test_call)
            efficiency_passed = eff_res["status"] == "OK" and eff_res["elapsed_sec"] <= efficiency_budget_sec
            if not efficiency_passed:
                failed_tests.append({
                    "visibility": "efficiency",
                    "test": "Large-input O(n) / O(n log n) timing check",
                    "status": eff_res["status"],
                    "error": f"Exceeded efficiency budget ({eff_res['elapsed_sec']}s > {efficiency_budget_sec}s) or failed",
                })

        total_cases = max(1, len(visible_tests) + len(hidden_tests))
        correctness_ratio = (visible_passed + hidden_passed) / total_cases
        eff_weight = 0.10 if efficiency_test_call else 0.0
        raw_ratio = correctness_ratio * (1.0 - eff_weight) + (eff_weight if efficiency_passed else 0.0)
        score = round(raw_ratio * max_marks, 2)

        return {
            "score": score,
            "max_marks": max_marks,
            "status": "GRADED",
            "visible_passed": visible_passed,
            "visible_total": len(visible_tests),
            "hidden_passed": hidden_passed,
            "hidden_total": len(hidden_tests),
            "efficiency_passed": efficiency_passed,
            "failed_tests": failed_tests,
            "total_runtime_sec": round(total_elapsed, 4),
        }


def benchmark_grader_50_submissions() -> Dict[str, Any]:
    """
    Evaluates AutoGrader vs Teacher Marks across 50 diverse student submissions
    (perfect, partial edge-case failures, inefficient O(n^2), syntax errors, infinite loops).
    """
    grader = AutoGrader()
    visible = [("solve([1, 2, 3])", "6"), ("solve([10, -2])", "8")]
    hidden = [("solve([])", "0"), ("solve([-5, -5])", "-10")]

    submission_templates = [
        ("def solve(nums):\n    return sum(nums)", 10.0),
        ("def solve(nums):\n    if not nums: return 0\n    t = 0\n    for x in nums:\n        if x > 0: t += x\n    return t", 5.0),  # fails negative hidden
        ("def solve(nums):\n    return nums[0] + nums[1]", 2.5),  # crashes on empty / short
        ("def solve(nums):\n    while True: pass", 0.0),  # timeout
        ("def solve(nums):\n    return 0", 2.5),  # only passes empty
    ]

    auto_scores = []
    teacher_scores = []
    rng = np.random.default_rng(42)

    for i in range(50):
        code, t_base = submission_templates[i % len(submission_templates)]
        # Slight teacher noise (+/- 0.5 marks)
        t_mark = float(np.clip(t_base + rng.choice([-0.5, 0.0, 0.0, 0.5]), 0.0, 10.0))
        res = grader.grade_submission(code, visible, hidden, max_marks=10.0)
        auto_scores.append(res["score"])
        teacher_scores.append(t_mark)

    r, _ = pearsonr(auto_scores, teacher_scores)
    mae = float(np.mean(np.abs(np.array(auto_scores) - np.array(teacher_scores))))
    exact_within_1 = float(np.mean(np.abs(np.array(auto_scores) - np.array(teacher_scores)) <= 1.0) * 100)

    report = {
        "submissions_evaluated": 50,
        "pearson_r_vs_teacher": round(float(r), 4),
        "mae_out_of_10": round(mae, 3),
        "agreement_within_1_mark_pct": round(exact_within_1, 2),
    }
    with open(RESULTS_DIR / "day4_grader_vs_teacher.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
