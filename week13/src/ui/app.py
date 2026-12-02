"""
Day 5 — Tasks 1 & 3: Ilm Academy Student & Teacher Streamlit Portal.
Provides Role-Based Access view:
- Student Portal: Personalised UrduLish Learning Path, Socratic AI Tutor (4-stage Hint Ladder), Sandbox Code Playground.
- Teacher Dashboard: Class Mastery Heatmap, Weak Concepts, At-Risk Students (SHAP), Grading Queue,
  Question Bank Health (IRT), Tutor Safety Telemetry, and Side-by-Side Plagiarism Review (Flag-Only).
"""

import json
import pandas as pd
import plotly.express as px
import streamlit as st

from week13.src.config import DATA_DIR, LEARNER_DATA_DIR, RESULTS_DIR
from week13.src.day1.concept_graph import ConceptGraph
from week13.src.day2.adaptive_engine import AdaptiveLearningEngine
from week13.src.day2.learning_path import LearningPathGenerator
from week13.src.day3.socratic_tutor import SocraticTutor
from week13.src.day4.code_grader import AutoGrader
from week13.src.day4.code_feedback import CodeFeedbackAgent
from week13.src.day4.plagiarism_detector import PlagiarismDetector


st.set_page_config(page_title="Ilm Academy — AI Tutor & Teacher Dashboard", layout="wide")


@st.cache_resource
def load_core():
    cg = ConceptGraph()
    q_path = DATA_DIR / "question_bank.json"
    questions = json.loads(q_path.read_text(encoding="utf-8")) if q_path.exists() else []
    engine = AdaptiveLearningEngine(cg, questions)
    return {
        "cg": cg,
        "questions": questions,
        "lp": LearningPathGenerator(cg, engine),
        "tutor": SocraticTutor(),
        "grader": AutoGrader(),
        "feedback": CodeFeedbackAgent(),
        "plagiarism": PlagiarismDetector(),
    }


core = load_core()

st.sidebar.title("🎓 Ilm Academy Platform")
role = st.sidebar.radio("Role-Based Access (RBAC)", ["Student App (Ali / Sara)", "Teacher Dashboard (Prof. Usman)"])

if role.startswith("Student"):
    st.title("👨‍🎓 Ilm Academy — Personalised AI Learning Portal")
    persona = st.sidebar.selectbox("Active Student", ["Ali (STU_0001)", "Sara (STU_0002)", "Bilal (STU_0003)", "Ayesha (STU_0004)"])
    sid = persona.split("(")[1].rstrip(")")
    sname = persona.split(" ")[0]
    lang = st.sidebar.radio("Tutor Language", ["UrduLish", "English"])

    tab_path, tab_tutor, tab_code = st.tabs(["🗺️ My Adaptive Path", "🤖 Socratic AI Tutor", "💻 Safe Code Playground"])

    with tab_path:
        m_file = LEARNER_DATA_DIR / "student_mastery.json"
        m_all = json.loads(m_file.read_text(encoding="utf-8")) if m_file.exists() else {}
        stu_m = m_all.get(sid, {"variables": 0.9, "for_loops": 0.85, "functions_basics": 0.35})
        slip = 0.30 if sname == "Sara" else 0.08
        path_res = core["lp"].build_path(sid, sname, stu_m, slip_rate=slip, steps=5)
        st.success(path_res["urdulish_motivation"])
        st.metric("Total Estimated Session Time", f"{path_res['total_estimated_minutes']} mins")
        st.dataframe(pd.DataFrame(path_res["path"]), use_container_width=True)

    with tab_tutor:
        st.subheader("1 AM Socratic AI Tutor (Hint Ladder — Zero Solution Leakage)")
        q_input = st.text_input("Ask your doubt:", value="Mera recursion function RecursionError de raha hai!")
        stage = st.slider("Hint Ladder Stage (1=Question -> 4=Similar Example)", 1, 4, 1)
        if st.button("Ask Socratic Tutor"):
            res = core["tutor"].respond(q_input, mastery_score=0.35, language=lang, hint_stage=stage)
            if res["blocked"]:
                st.warning(f"Guardrail Activated ({res['block_reason']}): {res['response']}")
            else:
                st.info(res["response"])

    with tab_code:
        st.subheader("Sandboxed Auto-Grader & Ruff/Radon Coach")
        default_code = "def solve(nums):\n    return sum(x for x in nums if x > 0)\n"
        code_txt = st.text_area("Write `solve(nums)` (sum all elements):", value=default_code, height=160)
        if st.button("Run in Sandbox & Get Feedback"):
            gr = core["grader"].grade_submission(code_txt, [("solve([1, 2, 3])", "6")], [("solve([-2, 5])", "3")], max_marks=10.0)
            fb = core["feedback"].generate_feedback(code_txt, gr, concept_id="for_loops", language=lang)
            st.metric("Auto-Grade Score", f"{gr['score']} / {gr['max_marks']}")
            st.write("**Failed Tests Explanation:**", fb["failed_tests_explanation"])
            st.write("**One Actionable Improvement:**", fb["one_improvement"])
            st.write("**Code Quality (Ruff & Radon):**", fb["code_quality"])
            st.write("**Grounded Lesson Link:**", fb["lesson_link"])

else:
    st.title("👩‍🏫 Ilm Academy — Teacher Operations & Analytics Dashboard")
    col1, col2, col3, col4 = st.columns(4)
    eda = json.loads((RESULTS_DIR / "day1_eda_summary.json").read_text()) if (RESULTS_DIR / "day1_eda_summary.json").exists() else {}
    drop_list = json.loads((LEARNER_DATA_DIR / "dropout_predictions.json").read_text()) if (LEARNER_DATA_DIR / "dropout_predictions.json").exists() else []
    calib = json.loads((RESULTS_DIR / "day3_difficulty_calibration.json").read_text()) if (RESULTS_DIR / "day3_difficulty_calibration.json").exists() else {}
    teval = json.loads((RESULTS_DIR / "day3_tutor_eval.json").read_text()) if (RESULTS_DIR / "day3_tutor_eval.json").exists() else {}

    col1.metric("Active Cohort", f"{eda.get('total_students', 1000)} Students")
    col2.metric("High/Critical Risk Students", sum(1 for s in drop_list if s["risk_level"] in ("CRITICAL", "HIGH")))
    col3.metric("Question Bank Active / Retired", f"{calib.get('active_questions', 209)} / {calib.get('retired_questions_count', 6)}")
    col4.metric("Tutor Answer Leakage", f"{teval.get('answer_leakage_rate_pct', 0.0)}%")

    t_heat, t_risk, t_plag, t_health = st.tabs(["🔥 Class Mastery Heatmap", "🚨 At-Risk Students (SHAP)", "🕵️ Plagiarism Queue (Flag-Only)", "📊 Question Bank & Tutor Usage"])

    with t_heat:
        inter_path = LEARNER_DATA_DIR / "interactions.csv"
        if inter_path.exists():
            df_i = pd.read_csv(inter_path)
            piv = df_i.pivot_table(index="week", columns="concept_id", values="correct", aggfunc="mean").fillna(0.0)
            fig = px.imshow(piv.iloc[:, :18], color_continuous_scale="RdYlGn", aspect="auto", title="Weekly Mastery Heatmap (First 18 Concepts)")
            st.plotly_chart(fig, use_container_width=True)
            st.write("**Weakest Concepts Alert:**", eda.get("hardest_5_concepts", [])[:5])

    with t_risk:
        st.subheader("LightGBM + SHAP Early-Warning Queue")
        df_risk = pd.DataFrame([s for s in drop_list if s["risk_level"] in ("CRITICAL", "HIGH")][:25])
        st.dataframe(df_risk, use_container_width=True)

    with t_plag:
        st.subheader("Side-by-Side Plagiarism Inspection (Flag Only — Human Final Decision)")
        plag_res = json.loads((RESULTS_DIR / "day4_plagiarism_results.json").read_text()) if (RESULTS_DIR / "day4_plagiarism_results.json").exists() else {}
        for pair in plag_res.get("flagged_pairs_sample", []):
            with st.expander(f"FLAGGED: {pair['student_a']} vs {pair['student_b']} (Combined Score: {pair['combined_score']})"):
                st.write(f"**AST MOSS Similarity:** {pair['ast_moss_similarity']} | **Embedding Similarity:** {pair['embedding_similarity']}")
                st.code("\n".join(pair["side_by_side_diff_preview"]), language="diff")
                st.info("Policy: FLAG_FOR_HUMAN_REVIEW only — Instructor makes final decision.")

    with t_health:
        st.json({"question_bank_calibration": calib, "tutor_safety_eval": teval})
