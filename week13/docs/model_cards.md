# Ilm Academy — Model Cards

## 1. Knowledge Tracing Suite (BKT, PFA, PyTorch DKT)
- **Task**: Predict next-item binary correctness $P(y_{i,t}=1 \mid \text{history}_{i,1..t-1}, c_t)$.
- **Training Data**: 1,000 simulated ASSISTments/EdNet-format learners across 43 Python concepts (`data/learner_data/interactions.csv`), evaluated on a **strict 80/20 student-level split** (`GroupShuffleSplit` on `student_id`).
- **Inputs / Outputs**: `(student_id, concept_id, prior_successes, prior_failures)` $\rightarrow$ success probability $[0, 1]$.
- **Limitations**: BKT assumes binary latent states per concept; DKT captures cross-concept transfer across sequences.

## 2. 1PL / 2PL Item Response Theory (IRT) Calibrator
- **Task**: Joint estimation of learner latent ability $\theta_i$, item difficulty $b_j$, and item discrimination $a_j$.
- **Safety / Quality Gate**: Automatically flags questions with $a_j < 0.25$ or $|b_j| > 3.0$ for teacher retirement (`results/day2_irt_calibration.json`).

## 3. LightGBM Dropout Early-Warning Classifier
- **Task**: Predict student dropout risk after Week 3 using only Weeks 1–3 behavioral & accuracy signals (zero future leakage).
- **Explainability**: `shap.TreeExplainer` exposes per-student risk drivers (`early_accuracy`, `avg_video_watch_pct`, `failure_streak_max`, `week1_2_acc_drop`).
- **Action Tiers**: `CRITICAL` ($\ge 0.75$), `HIGH` ($\ge 0.50$), `MEDIUM` ($\ge 0.30$), `LOW` ($< 0.30$).

## 4. Socratic AI Tutor (RAG + Hint Ladder)
- **Grounding**: Retrieves exclusively from indexed Ilm Academy course transcripts & slides in ChromaDB, citing lesson ID + video timestamp.
- **Safety Invariant**: 0.0% full-solution leakage across 50 adversarial & pedagogical test conversations (`results/day3_tutor_eval.json`).

## 5. Written Answer Rubric Grader & Bias Audit
- **Agreement**: Benchmarked via Quadratic Weighted Cohen's Kappa ($\kappa$) against 2 independent human raters.
- **Fairness**: Audited for score residual parity across **English** and **UrduLish** student explanations.
