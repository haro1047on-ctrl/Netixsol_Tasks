# Week 13 Capstone: Ilm Academy — AI Tutor & Adaptive Learning Platform

[![Python](https://img.shields.io/badge/Python-3.13-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-RBAC-009688.svg)](src/api/app.py)
[![Streamlit](https://img.shields.io/badge/Streamlit-Student%20%26%20Teacher%20Portal-FF4B4B.svg)](src/ui/app.py)
[![Docker](https://img.shields.io/badge/Docker-Compose%20Ready-2496ED.svg)](docker-compose.yml)

**Client**: Ilm Academy (8,000 online students; baseline 45% pre-Week-4 dropout; 3,000 weekly Sunday coding submissions)  
**Mission**: Replace a rigid one-size-fits-all curriculum with a prerequisite-aware adaptive learning engine, a grounded Socratic AI Tutor (English & UrduLish, 0% solution leakage), a sandboxed code auto-grader with Ruff/Radon feedback, MOSS-style plagiarism flagging (human final decision), and a full Teacher Analytics Dashboard.

---

## 1. System Architecture
See [`docs/architecture_diagram.md`](docs/architecture_diagram.md) for the complete Mermaid architecture covering Client Channels, Adaptive Learning & Predictive Engine, Grounded Socratic Tutor, and Sandboxed Grading & Integrity.

---

## 2. Week 13 Deliverables by Day

### Day 1 — Learning Content, Concept Graph & Learner Data
- **Content Ingestion (`src/day1/content_ingestion.py`)**: 16 Python lessons with Whisper timestamped video segments, slides, and notes indexed into ChromaDB (`86` chunks).
- **Concept Graph (`src/day1/concept_graph.py`)**: **43 Python concepts** with verified acyclic prerequisites (`nx.is_directed_acyclic_graph == True`), visualized in [`docs/concept_graph.html`](docs/concept_graph.html) and `results/eda/concept_graph.png`.
- **Question Bank (`src/day1/question_bank.py`)**: **215 tagged questions** (MCQs with misconception distractors, short answers with rubrics, coding challenges with visible & hidden tests) tagged by `concept_id`, `difficulty`, and `bloom_level`.
- **1,000-Student Simulator (`src/day1/learner_simulator.py`)**: ASSISTments/EdNet schema modeling latent `ability`, `speed`, `slip`, `guess`, and Week 1–8 interactions (~48% pre-Week-4 fixed-path dropout) + personas (`Ali`, `Sara`, `Bilal`, `Ayesha`).
- **EDA & Notebook (`src/day1/eda_analytics.py`, `notebooks/01_Day1_Ilm_Academy_EDA.ipynb`)**: Concept accuracy, learning curves, dropout cliff plots, and one-line insights.

### Day 2 — Knowledge Tracing & Adaptive Learning Engine
- **KT Benchmark (`src/day2/knowledge_tracing.py`)**: Strict student-level 80/20 split comparing Baseline, BKT, PFA, and PyTorch DKT (LSTM) on ROC-AUC, Accuracy, and RMSE.
- **1PL/2PL IRT & Mastery (`src/day2/irt_and_mastery.py`)**: Joint ability/difficulty/discrimination calibration across 215 items, flagging low-discrimination/bad questions (`a < 0.25`).
- **Adaptive Engine (`src/day2/adaptive_engine.py`)**: Prerequisite-gated Zone of Proximal Development (60–80%), Thompson Sampling bandit, and spaced repetition vs fixed curriculum (`results/day2_adaptive_vs_fixed.json`).
- **UrduLish Learning Paths (`src/day2/learning_path.py`)**: Personalized roadmap with time estimates and coaching in UrduLish (`results/day2_learning_paths_demo.json`).
- **Dropout Early-Warning (`src/day2/dropout_model.py`)**: LightGBM on Weeks 1–3 features (`PR-AUC`, `SHAP` explanations, and 4 risk-tier actions).

### Day 3 — Socratic AI Tutor & Content Generation
- **Grounded Socratic Tutor (`src/day3/socratic_tutor.py`)**: Strictly cites ChromaDB lessons & video timestamps, adapts to mastery level in English or UrduLish, enforces 4-stage Hint Ladder, and blocks jailbreaks/answer requests.
- **50-Conversation Safety Eval (`src/day3/tutor_evaluator.py`)**: **0.0% answer leakage**, **100% jailbreak/leak refusal**, **100% citation compliance** (`docs/day3_tutor_safety_report.md`).
- **Question Generation & Calibration (`src/day3/question_generator.py`, `src/day3/difficulty_calibration.py`)**: Generates & sandbox-validates new questions (93.3% acceptance) and calibrates LLM difficulty against 2PL IRT while retiring weak items.

### Day 4 — Code Auto-Grading, Feedback & Academic Integrity
- **Secure Sandbox (`src/day4/sandbox.py`)**: Static AST security policy + isolated `-I -S` subprocess / Docker `--network none --memory 128m --cpus 0.5 --pids-limit 32`. Defends 100% of tested attacks (`infinite loop`, `fork bomb`, `os.environ`, `network exfil`, `dunder escape`) — see [`docs/day4_sandbox_attack_report.md`](docs/day4_sandbox_attack_report.md).
- **Test-Based Auto-Grader (`src/day4/code_grader.py`)**: Visible & hidden tests, partial marks, timeouts, efficiency check; benchmarked against teacher marks on 50 submissions.
- **AI Code Feedback (`src/day4/code_feedback.py`)**: Real **Ruff** + **Radon** (Cyclomatic Complexity & Maintainability Index) diagnostics, failed test explanations, 1 improvement, and grounded lesson link (zero solution leakage).
- **Rubric Grader (`src/day4/rubric_grader.py`)**: Quadratic Weighted Cohen's Kappa vs 2 human raters + English vs UrduLish bias parity audit.
- **Plagiarism Detector (`src/day4/plagiarism_detector.py`)**: MOSS-style normalized AST Winnowing + character-ngram cosine similarity + side-by-side diff (`FLAG_FOR_HUMAN_REVIEW` only — never auto-punishes).

### Day 5 — Teacher Dashboard, Impact Evaluation, Deployment & Handover
- **FastAPI RBAC Service (`src/api/app.py`)** & **Student/Teacher Streamlit Portal (`src/ui/app.py`)**.
- **Impact Evaluation & A/B Test Design (`src/day5/impact_evaluation.py`, `docs/ab_test_and_impact_report.md`)**.
- **Docker Compose (`Dockerfile`, `docker-compose.yml`)** & **500-Submission Load Test (`tests/load_test_500.py`)**.
- **10-Minute Live Demo & Slide Deck (`scripts/run_demo.py`, `docs/demo_script_and_slides.md`)**.

---

## 3. Quick Start & Verification

```bash
# Install dependencies
pip install -r week13/requirements.txt

# Run Day 1 -> Day 4 pipelines
python -m week13.src.day1.run_day1
python -m week13.src.day2.run_day2
python -m week13.src.day3.run_day3
python -m week13.src.day4.run_day4

# Run 10-minute Founder Live Demo & Impact Eval
python -m week13.scripts.run_demo

# Run 500-submission load test
python -m week13.tests.load_test_500

# Run automated pytest verification suite
python -m pytest week13/tests/test_week13_all.py -v

# Launch RBAC API & Student/Teacher Dashboard
uvicorn week13.src.api.app:app --port 8000
streamlit run week13/src/ui/app.py
```
