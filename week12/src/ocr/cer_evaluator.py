"""
Character Error Rate (CER) and Word Error Rate (WER) Evaluation Module.
Used to rigorously benchmark OCR engines on legal Urdu and multilingual documents.
"""

from typing import Dict, Any, Tuple
import Levenshtein


class OCREvaluator:
    """
    Computes Levenshtein-distance based Character Error Rate (CER),
    Word Error Rate (WER), and accuracy metrics.
    """

    @staticmethod
    def compute_cer(reference: str, hypothesis: str) -> float:
        """
        CER = Levenshtein distance(reference, hypothesis) / len(reference)
        Normalized to [0.0, 1.0+] (lower is better; 0.0 is perfect match).
        """
        ref_clean = reference.strip()
        hyp_clean = hypothesis.strip()

        if not ref_clean:
            return 0.0 if not hyp_clean else 1.0

        dist = Levenshtein.distance(ref_clean, hyp_clean)
        return float(dist / len(ref_clean))

    @staticmethod
    def compute_wer(reference: str, hypothesis: str) -> float:
        """
        Word Error Rate based on word tokenization.
        """
        ref_words = reference.strip().split()
        hyp_words = hypothesis.strip().split()

        if not ref_words:
            return 0.0 if not hyp_words else 1.0

        # Levenshtein distance on list of strings via editops or token mapping
        dist = Levenshtein.distance(" ".join(ref_words), " ".join(hyp_words))
        # Word level edit distance
        d = OCREvaluator._word_edit_distance(ref_words, hyp_words)
        return float(d / len(ref_words))

    @staticmethod
    def _word_edit_distance(r: list[str], h: list[str]) -> int:
        n = len(r)
        m = len(h)
        dp = [[0] * (m + 1) for _ in range(n + 1)]
        for i in range(n + 1):
            dp[i][0] = i
        for j in range(m + 1):
            dp[0][j] = j
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                if r[i - 1] == h[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
                else:
                    dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
        return dp[n][m]

    @staticmethod
    def detailed_evaluation(reference: str, hypothesis: str) -> Dict[str, Any]:
        """
        Computes CER, WER, Character Accuracy, edit distance, and operations.
        """
        ref_clean = reference.strip()
        hyp_clean = hypothesis.strip()

        char_dist = Levenshtein.distance(ref_clean, hyp_clean)
        cer = OCREvaluator.compute_cer(ref_clean, hyp_clean)
        wer = OCREvaluator.compute_wer(ref_clean, hyp_clean)

        # Character accuracy: 1 - CER, floored at 0.0
        char_accuracy = max(0.0, 1.0 - cer)

        # Error breakdown using editops
        editops = Levenshtein.editops(ref_clean, hyp_clean)
        substitutions = sum(1 for op in editops if op[0] == 'replace')
        deletions = sum(1 for op in editops if op[0] == 'delete')
        insertions = sum(1 for op in editops if op[0] == 'insert')

        return {
            "cer": round(cer, 4),
            "wer": round(wer, 4),
            "char_accuracy_pct": round(char_accuracy * 100, 2),
            "ref_length_chars": len(ref_clean),
            "hyp_length_chars": len(hyp_clean),
            "ref_length_words": len(ref_clean.split()),
            "hyp_length_words": len(hyp_clean.split()),
            "edit_distance": char_dist,
            "error_breakdown": {
                "substitutions": substitutions,
                "deletions": deletions,
                "insertions": insertions
            }
        }
