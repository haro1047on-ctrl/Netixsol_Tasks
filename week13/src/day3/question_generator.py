"""
Day 3 — Task 4: Automated Question Generation & Sandbox Validation.
Generates MCQs with misconception-based distractors, short answers, and coding problems with unit tests,
validates every item (schema, AST syntax, distractor quality, test execution), and reports acceptance rate.
"""

import ast
import json
from typing import Dict, Any, List

from week13.src.config import DATA_DIR, RESULTS_DIR
from week13.src.day1.concept_graph import CONCEPTS_SPEC


def generate_candidate_questions() -> List[Dict[str, Any]]:
    """
    Generates 30 new candidate questions across key Python concepts (including 2 intentionally flawed
    candidates to verify the validation pipeline accurately rejects bad items and computes acceptance rate).
    """
    candidates: List[Dict[str, Any]] = []
    target_concepts = CONCEPTS_SPEC[:12]

    for idx, c in enumerate(target_concepts, 1):
        cid = c["id"]
        cname = c["name"]
        # 1. Valid MCQ with misconception-based distractors
        candidates.append({
            "question_id": f"GEN_MCQ_{idx:03d}",
            "concept_id": cid,
            "question_type": "mcq",
            "predicted_difficulty": c["difficulty"],
            "bloom_level": "Understand",
            "prompt": f"A student debugging {cname} encounters an unexpected result. Which misconception explains it?",
            "options": [
                f"Correct mental model: {cname} obeys Python's evaluation rules",
                "Misconception A: Python auto-converts all variables to strings silently",
                "Misconception B: Indentation has no effect inside Python blocks",
                "Misconception C: Variables retain values across separate test runs automatically",
            ],
            "correct_answer": f"Correct mental model: {cname} obeys Python's evaluation rules",
            "misconception_tags": {
                "Misconception A": "Implicit dynamic coercion fallacy",
                "Misconception B": "C/Java brace-scope transfer error",
                "Misconception C": "Stateful interpreter persistence fallacy",
            },
        })

        # 2. Valid Coding question with test assertions
        candidates.append({
            "question_id": f"GEN_CODE_{idx:03d}",
            "concept_id": cid,
            "question_type": "coding",
            "predicted_difficulty": min(5, c["difficulty"] + 1),
            "bloom_level": "Apply",
            "prompt": f"Write `solve(nums)` applying {cname} to return the count of strictly positive integers.",
            "reference_solution": "def solve(nums):\n    return sum(1 for x in nums if isinstance(x, int) and x > 0)",
            "unit_tests": [
                "assert solve([1, -2, 3, 0]) == 2",
                "assert solve([]) == 0",
                "assert solve([-5, -1]) == 0",
            ],
        })

    # 3. Add 4 valid Short Answer questions
    for idx, c in enumerate(target_concepts[:4], 1):
        candidates.append({
            "question_id": f"GEN_SA_{idx:03d}",
            "concept_id": c["id"],
            "question_type": "short_answer",
            "predicted_difficulty": c["difficulty"],
            "bloom_level": "Analyze",
            "prompt": f"Compare best practices vs common anti-patterns when implementing {c['name']}.",
            "rubric_keywords": ["readability", "edge case", c["id"].replace("_", " ")],
            "reference_answer": f"Follow Python idioms for {c['name']} while guarding edge cases and preserving readability.",
        })

    # 4. Inject 2 defective generated items to test automated validator rejection
    candidates.append({
        "question_id": "GEN_BAD_MCQ",
        "concept_id": "recursion",
        "question_type": "mcq",
        "predicted_difficulty": 3,
        "bloom_level": "Remember",
        "prompt": "Broken duplicate distractor MCQ?",
        "options": ["Same", "Same", "Other", "Other2"],
        "correct_answer": "NotInOptions",
        "misconception_tags": {},
    })
    candidates.append({
        "question_id": "GEN_BAD_CODE",
        "concept_id": "for_loops",
        "question_type": "coding",
        "predicted_difficulty": 3,
        "bloom_level": "Apply",
        "prompt": "Broken test coding question",
        "reference_solution": "def solve(x):\n    return x + 1",
        "unit_tests": ["assert solve(2) == 999"],  # failing assertion!
    })

    return candidates


def validate_generated_questions(candidates: List[Dict[str, Any]]) -> Dict[str, Any]:
    accepted = []
    rejected = []

    for item in candidates:
        qtype = item.get("question_type")
        ok = True
        reason = "Valid"

        if qtype == "mcq":
            opts = item.get("options", [])
            if len(opts) != 4 or len(set(opts)) != 4:
                ok, reason = False, "Duplicate or missing MCQ options"
            elif item.get("correct_answer") not in opts:
                ok, reason = False, "Correct answer missing from options"
            elif not item.get("misconception_tags"):
                ok, reason = False, "Missing misconception-based distractor tags"

        elif qtype == "coding":
            sol = item.get("reference_solution", "")
            tests = item.get("unit_tests", [])
            try:
                ast.parse(sol)
                ns: Dict[str, Any] = {}
                exec(sol, {"__builtins__": {"sum": sum, "len": len, "isinstance": isinstance, "int": int, "range": range}}, ns)
                for t in tests:
                    exec(t, ns)
            except Exception as e:
                ok, reason = False, f"Reference solution or unit test failed validation: {e}"

        elif qtype == "short_answer":
            if len(item.get("rubric_keywords", [])) < 2 or not item.get("reference_answer"):
                ok, reason = False, "Missing rubric keywords or reference answer"

        if ok:
            accepted.append(item)
        else:
            rejected.append({"question_id": item["question_id"], "reason": reason})

    out_path = DATA_DIR / "generated_questions_validated.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(accepted, f, indent=2, ensure_ascii=False)

    report = {
        "total_generated": len(candidates),
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "acceptance_rate_pct": round(len(accepted) / len(candidates) * 100, 2),
        "rejected_items": rejected,
        "output_file": str(out_path),
    }
    with open(RESULTS_DIR / "day3_question_generation.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
