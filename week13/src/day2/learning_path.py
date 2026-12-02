"""
Day 2 — Task 4: Personalised Learning Path Generator with Estimated Time & UrduLish Motivation.
"""

from typing import Dict, Any, List
from week13.src.config import MASTERY_THRESHOLD
from week13.src.day1.concept_graph import ConceptGraph
from week13.src.day2.adaptive_engine import AdaptiveLearningEngine


class LearningPathGenerator:
    """
    Generates an actionable multi-step learning path per student with time estimates and UrduLish coaching.
    """

    def __init__(self, concept_graph: ConceptGraph, adaptive_engine: AdaptiveLearningEngine):
        self.cg = concept_graph
        self.engine = adaptive_engine

    def build_path(
        self,
        student_id: str,
        student_name: str,
        student_mastery: Dict[str, float],
        student_ability: float = 0.0,
        slip_rate: float = 0.10,
        steps: int = 5,
    ) -> Dict[str, Any]:
        simulated_m = dict(student_mastery)
        days_map = {cid: 4 if m >= MASTERY_THRESHOLD else 0 for cid, m in simulated_m.items()}
        path_steps: List[Dict[str, Any]] = []
        total_minutes = 0

        for step_num in range(1, steps + 1):
            rec = self.engine.recommend_next(simulated_m, days_map, student_ability)
            cid = rec["concept_id"]
            est_mins = 15 + rec["difficulty"] * 6
            if slip_rate > 0.22:
                est_mins += 5  # extra reflection check for fast/careless learners like Sara
            total_minutes += est_mins

            path_steps.append({
                "step": step_num,
                "concept_id": cid,
                "concept_name": rec["concept_name"],
                "recommended_question_id": rec["question_id"],
                "mode": "Spaced Repetition Review" if rec.get("is_spaced_repetition_review") else "New ZPD Mastery",
                "predicted_success_pct": round(rec["predicted_success_prob"] * 100, 1),
                "estimated_minutes": est_mins,
            })
            # Assume student improves on recommended step
            simulated_m[cid] = min(0.95, simulated_m.get(cid, 0.25) + 0.45)
            days_map[cid] = 0

        # Craft personalized UrduLish motivating message
        strong = [k for k, v in student_mastery.items() if v >= 0.75]
        weak = [k for k, v in student_mastery.items() if v < 0.50]

        if slip_rate > 0.22:
            urdulish_msg = (
                f"Wah {student_name}! Aap ki speed aur concept samajhne ki ability zabardast hai, "
                f"bas jaldi mein choti careless mistakes (slip={slip_rate:.0%}) ho rahi hain. "
                f"Har step par 30 seconds extra code dry-run karein — aap easily 95%+ score kar sakte hain!"
            )
        elif strong and weak:
            urdulish_msg = (
                f"Shabash {student_name}! {', '.join(strong[:2])} mein aap ki grip bohot solid hai. "
                f"Ab hum step-by-step {', '.join(weak[:2])} ko mazboot kareinge taake aglay modules bilkul aasaan lagain. "
                f"Roz sirf {total_minutes // steps} mins focus karein — aap zaroor master kar leinge!"
            )
        else:
            urdulish_msg = (
                f"Acha start hai {student_name}! Aap ka personalised roadmap ready hai ({total_minutes} mins total). "
                f"Chote steps mein practice karein aur agar kahin atak jayein to Socratic AI Tutor se hint zaroor lein!"
            )

        return {
            "student_id": student_id,
            "student_name": student_name,
            "total_estimated_minutes": total_minutes,
            "strong_concepts": strong[:5],
            "focus_concepts": weak[:5],
            "urdulish_motivation": urdulish_msg,
            "path": path_steps,
        }
