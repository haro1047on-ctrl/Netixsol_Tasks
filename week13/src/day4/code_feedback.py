"""
Day 4 — Task 3: AI Code Feedback (Failed Tests + Ruff + Radon Complexity + One Improvement + Lesson Link).
Never leaks the full reference solution.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, Any, List
from radon.complexity import cc_visit
from radon.metrics import mi_visit

from week13.src.day1.content_ingestion import ContentIngestionPipeline


class CodeFeedbackAgent:
    """
    Combines Ruff linting, Radon complexity/maintainability metrics, failed test diagnostics,
    and lesson-grounded improvement coaching without ever revealing full solution code.
    """

    def __init__(self, content_pipeline: ContentIngestionPipeline | None = None):
        self.content = content_pipeline or ContentIngestionPipeline()

    def analyze_quality(self, code: str) -> Dict[str, Any]:
        """Runs Ruff lint check and Radon Cyclomatic Complexity & Maintainability Index."""
        ruff_issues: List[str] = []
        with tempfile.TemporaryDirectory() as tmpdir:
            fpath = Path(tmpdir) / "sub.py"
            fpath.write_text(code, encoding="utf-8")
            try:
                proc = subprocess.run(
                    [sys.executable, "-m", "ruff", "check", "--output-format=json", str(fpath)],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                if proc.stdout.strip():
                    parsed = json.loads(proc.stdout)
                    for item in parsed[:5]:
                        ruff_issues.append(f"[{item.get('code')}] Line {item.get('location', {}).get('row')}: {item.get('message')}")
            except Exception:
                pass

        try:
            blocks = cc_visit(code)
            max_cc = max((b.complexity for b in blocks), default=1)
            mi_score = round(float(mi_visit(code, multi=True)), 2)
        except Exception:
            max_cc = 1
            mi_score = 50.0

        return {
            "ruff_warnings_count": len(ruff_issues),
            "ruff_warnings": ruff_issues,
            "radon_max_cyclomatic_complexity": max_cc,
            "radon_maintainability_index": mi_score,
        }

    def generate_feedback(
        self,
        student_code: str,
        grade_result: Dict[str, Any],
        concept_id: str = "functions_basics",
        language: str = "English",
    ) -> Dict[str, Any]:
        quality = self.analyze_quality(student_code)
        failed = grade_result.get("failed_tests", [])

        # Grounded lesson link
        hits = self.content.search(concept_id.replace("_", " "), concept_id=concept_id, n_results=1)
        if hits:
            m = hits[0]["metadata"]
            lesson_link = f"Lesson {m['lesson_id']} ({m['lesson_title']}) @ {m['timestamp_start']}–{m['timestamp_end']} [{m['video_url']}]"
        else:
            lesson_link = f"Lesson L07 @ 00:00–02:30 [https://ilmacademy.pk/courses/python/L07]"

        # Explain failures without giving solution code
        if failed:
            first_fail = failed[0]
            if first_fail.get("visibility") == "hidden":
                fail_explanation = f"Your code passed basic visible checks but failed a hidden edge case ({first_fail.get('status')}). Think about empty inputs, negative numbers, or boundary indices."
            else:
                fail_explanation = f"Test `{first_fail.get('test')}` failed ({first_fail.get('status')}): {first_fail.get('error', '')[:160]}"
        else:
            fail_explanation = "All visible and hidden test cases passed!"

        # Single focused improvement
        if failed:
            one_improvement = "Add an explicit guard check at the start of your function for edge inputs (empty list/zero/negative) and trace the loop state line by line."
        elif quality["ruff_warnings_count"] > 0:
            one_improvement = f"Clean up style warning: {quality['ruff_warnings'][0]}."
        elif quality["radon_max_cyclomatic_complexity"] > 5:
            one_improvement = "Simplify nested branches (Cyclomatic Complexity > 5) using early returns."
        else:
            one_improvement = "Consider adding concise type hints (e.g. `def solve(nums: list[int]) -> int:`) for readability."

        if language.lower().startswith("urdu"):
            one_improvement = f"Ek khaas behtari: {one_improvement} Poora solution khud refine karein!"

        return {
            "score": grade_result["score"],
            "max_marks": grade_result["max_marks"],
            "failed_tests_explanation": fail_explanation,
            "code_quality": quality,
            "one_improvement": one_improvement,
            "lesson_link": lesson_link,
            "contains_full_solution": False,
        }
