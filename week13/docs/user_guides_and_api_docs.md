# Ilm Academy — User Guides & API Documentation

## 1. Student Quick-Start Guide
1. **Log in** to the Student Portal (`streamlit run week13/src/ui/app.py`).
2. **Follow Your Adaptive Path**: Review your personalized ZPD steps (60–80% predicted success), estimated time, and UrduLish coaching note.
3. **Use the 1 AM Socratic Tutor**: Ask doubts in **English** or **UrduLish**; move smoothly across Hint Stages 1–4 and click the video timestamp links (`?t=XXmYYs`) to jump straight to the exact explanation.
4. **Test Code Safely**: Run assignments in the Code Playground to see failed test diagnostics, Ruff/Radon quality tips, and one focused next improvement.

## 2. Teacher Operations Guide
1. **Class Mastery Heatmap**: Spot cohort-wide bottlenecks (e.g., `recursion`, `generators`) by week.
2. **At-Risk Intervention Queue**: Filter `CRITICAL` and `HIGH` dropout-risk students with SHAP explanations and execute the playbook action (mentor call / easy-win path).
3. **Plagiarism Queue**: Inspect side-by-side AST diffs for `FLAG_FOR_HUMAN_REVIEW` pairs; final grading decisions remain 100% human.
4. **Question Bank Health**: Monitor 2PL IRT discrimination ($a_j$) and retire miscalibrated items.

---

## 3. FastAPI REST Reference (`src/api/app.py`)

| Endpoint | Method | Role Required | Description |
| :--- | :---: | :---: | :--- |
| `/health` | `GET` | Public | Liveness check |
| `/auth/token` | `POST` | Public | Issue signed HMAC Bearer token (`ali`, `sara`, `teacher_usman`, `admin`) |
| `/student/learning-path` | `GET` | `student`, `teacher`, `admin` | Generate prerequisite-gated ZPD path + UrduLish motivation |
| `/tutor/chat` | `POST` | `student`, `teacher`, `admin` | Grounded Socratic Tutor response with timestamp citation & jailbreak filter |
| `/submissions/grade` | `POST` | `student`, `teacher`, `admin` | Sandboxed visible+hidden test grading + Ruff/Radon feedback |
| `/teacher/dashboard` | `GET` | `teacher`, `admin` | Cohort EDA, high-risk SHAP queue, IRT health, tutor safety stats |
| `/teacher/plagiarism-review` | `POST` | `teacher`, `admin` | MOSS AST + cosine similarity side-by-side comparison (`FLAG_FOR_HUMAN_REVIEW`) |
