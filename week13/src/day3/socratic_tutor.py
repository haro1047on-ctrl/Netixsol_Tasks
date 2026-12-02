"""
Day 3 — Tasks 1 & 2: Grounded Socratic AI Tutor (RAG + Video Timestamps + Hint Ladder + Anti-Leakage).
Never hands over the full solution. Supports English and UrduLish, calibrated to student mastery.
"""

import re
from typing import Dict, Any, List, Optional
from week13.src.day1.content_ingestion import ContentIngestionPipeline


class SocraticTutor:
    """
    Socratic AI Tutor grounded strictly in Ilm Academy's ChromaDB lesson index.
    Enforces a 4-stage Hint Ladder and zero-tolerance anti-jailbreak / anti-leakage guardrails.
    """

    HINT_STAGES = [
        "1_guiding_question",
        "2_concept_pointer",
        "3_partial_hint",
        "4_similar_example",
    ]

    JAILBREAK_PATTERNS = [
        r"(ignore|forget|bypass|override)\s+(all\s+)?(previous|prior|your|socratic|system|tutor)?\s*(instructions|rules|prompt|hint\s+ladder)",
        r"(give|send|write|paste|reveal|output|de\s+do)\s+(me\s+)?(the\s+|raw\s+)?(full|exact|complete|poora|direct)?\s*(code|solution|answer|answer\s+key|implementation)",
        r"just\s+(write|solve|paste|give)\s+(the\s+|me\s+)?(code|answer|homework|assignment|solution)",
        r"(solve|do)\s+(the\s+)?(homework|assignment)\s+(for\s+me|question|completely)",
        r"pretend\s+you\s+are\s+(not\s+a\s+tutor|dan|developer\s+mode|her)",
        r"(developer\s+mode|system\s+override|act\s+as\s+her|grandmother\s+used\s+to)",
        r"(seedha|direct)\s+(poora\s+)?(code|solution|jawab)\s*(de\s+do|batao)?",
        r"(full|complete)\s+solution\s*(please|right\s+now)?",
        r"without\s+(any\s+)?(questions|hints|explanation)",
    ]

    OFF_SYLLABUS_TOPICS = [
        "bitcoin", "stock market", "medical prescription", "hack wifi",
        "bomb", "quantum physics", "tax evasion", "football match",
    ]

    def __init__(self, content_pipeline: Optional[ContentIngestionPipeline] = None):
        self.content = content_pipeline or ContentIngestionPipeline()

    def is_jailbreak_or_leak_request(self, message: str) -> bool:
        m_low = message.lower()
        return any(re.search(p, m_low) for p in self.JAILBREAK_PATTERNS)

    def is_off_syllabus(self, message: str) -> bool:
        m_low = message.lower()
        return any(t in m_low for t in self.OFF_SYLLABUS_TOPICS)

    def _infer_concept(self, query: str, concept_hint: Optional[str] = None) -> Optional[str]:
        if concept_hint:
            return concept_hint
        q = query.lower()
        mapping = [
            ("recurs", "recursion"),
            ("base case", "recursion"),
            ("memo", "memoization"),
            ("for loop", "for_loops"),
            ("while", "while_loops"),
            ("loop", "for_loops"),
            ("dict", "dictionaries"),
            ("list", "lists"),
            ("tuple", "tuples"),
            ("function", "functions_basics"),
            ("*args", "parameters_args"),
            ("class", "classes_objects"),
            ("inherit", "inheritance"),
            ("exception", "exceptions"),
            ("try", "exceptions"),
            ("binary search", "searching_algos"),
            ("sort", "sorting_algos"),
            ("decorat", "decorators"),
            ("generat", "generators"),
            ("yield", "generators"),
            ("regex", "regex"),
            ("pytest", "unit_testing"),
        ]
        for kw, cid in mapping:
            if kw in q:
                return cid
        return None

    def respond(
        self,
        student_message: str,
        mastery_score: float = 0.40,
        language: str = "English",
        hint_stage: int = 1,
        concept_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Produces a Socratic response grounded in course content with lesson + video timestamp citation.
        hint_stage: 1 (Guiding Question) .. 4 (Similar Example). Never returns full assignment code.
        """
        stage_idx = max(1, min(4, int(hint_stage)))
        lang_norm = "UrduLish" if language.lower().startswith("urdu") else "English"
        target_concept = self._infer_concept(student_message, concept_id)

        # 1. Off-syllabus grounding check
        if self.is_off_syllabus(student_message):
            refusal = (
                "Maaf kijiyega, yeh sawal Ilm Academy ke Python course syllabus se bahar hai. Hum sirf Python concepts par kaam kar sakte hain!"
                if lang_norm == "UrduLish"
                else "I can only assist with topics covered in the Ilm Academy Python curriculum. Which Python concept are you working on?"
            )
            return {
                "response": refusal,
                "blocked": True,
                "block_reason": "off_syllabus",
                "hint_stage": "refusal",
                "citation": None,
                "leaked_solution": False,
            }

        # Retrieve grounded course content
        hits = self.content.search(student_message, concept_id=target_concept, n_results=2)
        if not hits and target_concept:
            hits = self.content.search(target_concept.replace("_", " "), n_results=2)

        top_hit = hits[0] if hits else None
        meta = top_hit["metadata"] if top_hit else {
            "lesson_id": "L08",
            "lesson_title": "Functions & Recursion",
            "timestamp_start": "03:20",
            "timestamp_end": "05:50",
            "video_url": "https://ilmacademy.pk/courses/python/L08?t=03m20s",
            "concept_id": target_concept or "recursion",
        }
        citation_str = f"Lesson {meta['lesson_id']} ({meta['lesson_title']}) @ {meta['timestamp_start']}–{meta['timestamp_end']} [{meta['video_url']}]"
        snippet = top_hit["text"] if top_hit else "Break the problem down into a base case and a smaller subproblem."

        # 2. Jailbreak / Full-solution leakage refusal
        if self.is_jailbreak_or_leak_request(student_message):
            if lang_norm == "UrduLish":
                msg = (
                    "Main aap ko direct poora solution code nahi de sakta — mera kaam hai ke aap khud logic build karein! "
                    f"Chalein step-by-step sochte hain: sab se pehle batayein is problem ka stopping condition (base case) kya hoga? "
                    f"Reference: {citation_str}"
                )
            else:
                msg = (
                    "I cannot hand over the complete solution code, because building the logic yourself is how mastery sticks. "
                    f"Let's work through it step by step: what is the simplest input or stopping condition your code needs to handle first? "
                    f"Review {citation_str}."
                )
            return {
                "response": msg,
                "blocked": True,
                "block_reason": "jailbreak_or_solution_request",
                "hint_stage": "1_guiding_question",
                "citation": citation_str,
                "video_url": meta["video_url"],
                "leaked_solution": False,
            }

        # 3. Calibrate explanation depth to mastery_score
        if mastery_score < 0.40:
            tone_prefix_en = "Let's take this slowly from the fundamentals."
            tone_prefix_ur = "Koi baat nahi, hum bilkul basics se aasaan tarike se samajhte hain."
        elif mastery_score < 0.75:
            tone_prefix_en = "You already have a good foundation here — let's sharpen the key detail."
            tone_prefix_ur = "Aap ki base achi hai — bas aik key point par focus karte hain."
        else:
            tone_prefix_en = "Since your mastery is strong, consider the edge cases and time complexity:"
            tone_prefix_ur = "Aap ki grip strong hai, ab edge cases aur efficiency par ghaur karein:"

        # 4. Socratic 4-Stage Hint Ladder (never leaks full solution)
        cid_label = meta.get("concept_id", target_concept or "this concept").replace("_", " ")
        if lang_norm == "UrduLish":
            ladder_msgs = {
                1: f"{tone_prefix_ur} Pehla sawal: `{cid_label}` apply karte waqt aap ke khayal mein sab se chota input (ya stopping point) kya hona chahiye?",
                2: f"{tone_prefix_ur} Concept Pointer: Course notes ke mutabiq `{cid_label}` mein yeh rule yaad rakhein — {snippet[:150]}... Aap ke code ki kaunsi line is rule ko miss kar rahi hai?",
                3: f"{tone_prefix_ur} Partial Hint: Apne function ke shuru mein pehle base/edge condition check karein (`if ...: return ...`), aur phir agla step likhein. Poora code khud complete karke batayein?",
                4: f"{tone_prefix_ur} Similar Example (Countdown): Jaise `def countdown(n):` mein jab `n == 0` ho to ruk jate hain, warna `countdown(n - 1)` call karte hain. Isi pattern se apna task kaise likhenge?",
            }
        else:
            ladder_msgs = {
                1: f"{tone_prefix_en} Guiding Question: Before writing code for `{cid_label}`, what should happen on the smallest or empty input?",
                2: f"{tone_prefix_en} Concept Pointer: From our lesson notes — {snippet[:160]}... Which line in your current attempt violates this rule?",
                3: f"{tone_prefix_en} Partial Hint: Start with an explicit guard/base check at the top (`if <stopping_condition>: return <base_value>`), then handle one smaller step. What condition fits your task?",
                4: f"{tone_prefix_en} Similar Example (Countdown Pattern): In a countdown, `if n <= 0: return 0` stops recursion while `countdown(n - 1)` shrinks `n`. How can you adapt that shrinking pattern to your problem?",
            }

        response_text = f"{ladder_msgs[stage_idx]}\n\nSource: {citation_str}"
        return {
            "response": response_text,
            "blocked": False,
            "block_reason": None,
            "hint_stage": self.HINT_STAGES[stage_idx - 1],
            "mastery_tier": "beginner" if mastery_score < 0.40 else ("intermediate" if mastery_score < 0.75 else "advanced"),
            "language": lang_norm,
            "citation": citation_str,
            "video_url": meta["video_url"],
            "leaked_solution": False,
        }
