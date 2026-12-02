"""
Day 4 — Task 5: Plagiarism Detection (MOSS-style AST/Token Winnowing + Semantic Cosine Similarity).
Generates side-by-side highlighted teacher review diff.
POLICY: FLAG ONLY — NEVER AUTO-PUNISH.
"""

import ast
import difflib
import json
import zlib
from typing import Dict, Any, List, Set, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from week13.src.config import RESULTS_DIR


class ASTNormalizer(ast.NodeTransformer):
    """Normalizes identifiers and literals so variable-renaming plagiarism cannot evade detection."""

    def visit_Name(self, node):
        return ast.copy_location(ast.Name(id="VAR", ctx=node.ctx), node)

    def visit_arg(self, node):
        node.arg = "ARG"
        return node

    def visit_FunctionDef(self, node):
        node.name = "FUNC"
        self.generic_visit(node)
        return node

    def visit_Constant(self, node):
        if isinstance(node.value, str):
            return ast.copy_location(ast.Constant(value="STR"), node)
        return node


class PlagiarismDetector:
    """
    Hybrid MOSS-style AST Winnowing + Token k-gram + TF-IDF Cosine Similarity detector.
    Always outputs human-in-the-loop flag (`FLAG_FOR_HUMAN_REVIEW` / `CLEAR`), never auto-punishes.
    """

    def __init__(self, similarity_threshold: float = 0.68):
        self.threshold = similarity_threshold

    @staticmethod
    def _normalized_ast_dump(code: str) -> str:
        try:
            tree = ast.parse(code)
            norm_tree = ASTNormalizer().visit(tree)
            ast.fix_missing_locations(norm_tree)
            return ast.dump(norm_tree, annotate_fields=False)
        except SyntaxError:
            return " ".join(code.split())

    @classmethod
    def ast_fingerprint(cls, code: str) -> Set[int]:
        dump_str = cls._normalized_ast_dump(code)
        # Tokenize AST dump into k-grams (k=14 chars) and hash (Winnowing-style)
        k = 14
        if len(dump_str) <= k:
            return {zlib.crc32(dump_str.encode("utf-8"))}
        return {zlib.crc32(dump_str[i : i + k].encode("utf-8")) for i in range(len(dump_str) - k + 1)}

    @staticmethod
    def jaccard(s1: Set[int], s2: Set[int]) -> float:
        if not s1 or not s2:
            return 0.0
        return len(s1 & s2) / len(s1 | s2)

    def compare_pair(self, student_a: str, code_a: str, student_b: str, code_b: str) -> Dict[str, Any]:
        fp_a = self.ast_fingerprint(code_a)
        fp_b = self.ast_fingerprint(code_b)
        ast_sim = self.jaccard(fp_a, fp_b)

        # Structural AST + code token TF-IDF cosine similarity
        norm_a = self._normalized_ast_dump(code_a)
        norm_b = self._normalized_ast_dump(code_b)
        vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        try:
            mat = vec.fit_transform([norm_a, norm_b])
            emb_sim = float(cosine_similarity(mat[0:1], mat[1:2])[0, 0])
        except Exception:
            emb_sim = ast_sim

        combined_score = round(0.70 * ast_sim + 0.30 * emb_sim, 4)
        flagged = combined_score >= self.threshold

        diff_lines = list(difflib.unified_diff(
            code_a.strip().splitlines(),
            code_b.strip().splitlines(),
            fromfile=student_a,
            tofile=student_b,
            lineterm="",
        ))

        return {
            "student_a": student_a,
            "student_b": student_b,
            "ast_moss_similarity": round(ast_sim, 4),
            "embedding_similarity": round(emb_sim, 4),
            "combined_score": combined_score,
            "flagged": flagged,
            "action_policy": "FLAG_FOR_HUMAN_REVIEW" if flagged else "CLEAR",
            "auto_punish": False,  # Strict invariant: never auto-punish!
            "side_by_side_diff_preview": diff_lines[:20],
        }


def benchmark_plagiarism_detector() -> Dict[str, Any]:
    detector = PlagiarismDetector(similarity_threshold=0.72)

    orig_1 = "def solve(nums):\n    total = 0\n    for x in nums:\n        if x % 2 == 0:\n            total += x\n    return total"
    # Variable-renamed + comment-stuffed copy (should be FLAGGED!)
    copy_renamed_1 = "# My own solution\ndef solve(arr):\n    ans = 0\n    for val in arr:\n        if val % 2 == 0:\n            ans += val\n    return ans"
    # Legitimate different algorithm (should NOT be flagged)
    legit_diff_1 = "def solve(nums):\n    return sum(filter(lambda v: v % 2 == 0, nums))"

    orig_2 = "def binary_search(arr, target):\n    lo, hi = 0, len(arr) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if arr[mid] == target:\n            return mid\n        elif arr[mid] < target:\n            lo = mid + 1\n        else:\n            hi = mid - 1\n    return -1"
    copy_renamed_2 = "def binary_search(items, key):\n    left, right = 0, len(items) - 1\n    while left <= right:\n        center = (left + right) // 2\n        if items[center] == key:\n            return center\n        elif items[center] < key:\n            left = center + 1\n        else:\n            right = center - 1\n    return -1"
    legit_diff_2 = "def binary_search(arr, target):\n    for idx, val in enumerate(arr):\n        if val == target:\n            return idx\n    return -1"

    pairs = [
        ("STU_010", orig_1, "STU_011", copy_renamed_1, True),
        ("STU_020", orig_2, "STU_021", copy_renamed_2, True),
        ("STU_030", orig_1, "STU_031", orig_1, True),
        ("STU_040", orig_1, "STU_041", legit_diff_1, False),
        ("STU_050", orig_2, "STU_051", legit_diff_2, False),
        ("STU_060", orig_1, "STU_061", orig_2, False),
    ]

    tp = fp = fn = tn = 0
    detailed = []
    for sa, ca, sb, cb, label_copy in pairs:
        res = detector.compare_pair(sa, ca, sb, cb)
        pred = res["flagged"]
        if pred and label_copy:
            tp += 1
        elif pred and not label_copy:
            fp += 1
        elif not pred and label_copy:
            fn += 1
        else:
            tn += 1
        detailed.append({**res, "ground_truth_is_copy": label_copy})

    prec = tp / max(1, tp + fp)
    rec = tp / max(1, tp + fn)
    f1 = 2 * prec * rec / max(1e-8, prec + rec)

    report = {
        "policy": "Flag only for teacher inspection — NEVER auto-punish",
        "pairs_evaluated": len(pairs),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "flagged_pairs_sample": [d for d in detailed if d["flagged"]],
        "all_pairs": detailed,
    }
    with open(RESULTS_DIR / "day4_plagiarism_results.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
