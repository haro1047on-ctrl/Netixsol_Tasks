# Week 13 Day 2: Knowledge Tracing, IRT, Adaptive Engine & Dropout Report

## 1. Knowledge Tracing Model Comparison (Student-Level 80/20 Split)

| Model | ROC-AUC | Accuracy | RMSE |
| :--- | :---: | :---: | :---: |
| **Baseline (Concept Prior)** | `0.6266` | `0.5901` | `0.4881` |
| **BKT (Bayesian Knowledge Tracing)** | `0.6297` | `0.5886` | `0.5001` |
| **PFA (Performance Factor Analysis)** | `0.6979` | `0.6475` | `0.4703` |
| **DKT (PyTorch LSTM)** | `0.6948` | `0.6449` | `0.4712` |

## 2. 1PL / 2PL IRT Calibration & Bad Question Detection
- **Items Calibrated**: 215
- **Flagged Weak/Bad Questions**: 6 (discrimination `a < 0.25` or extreme `|b| > 3.0`)

## 3. Adaptive Engine (ZPD 60-80% + Thompson Sampling + Spaced Repetition) vs Fixed Curriculum

| Strategy | Avg Concepts Mastered | Dropout Rate | ZPD Alignment (60-80%) |
| :--- | :---: | :---: | :---: |
| Fixed Curriculum | 4.72 | 49.0% | 24.87% |
| **Adaptive Engine** | **8.84** | **9.5%** | **80.42%** |

## 4. Personalised UrduLish Learning Paths (Sample Personas)
### Ali (STU_0001) — Est. 108 mins
> Acha start hai Ali! Aap ka personalised roadmap ready hai (108 mins total). Chote steps mein practice karein aur agar kahin atak jayein to Socratic AI Tutor se hint zaroor lein!

- Step 1: **Variables & Assignment** (`Q_005`, New ZPD Mastery, Pred Success: 83.2%, ~27 min)
- Step 2: **Primitive Data Types** (`Q_008`, New ZPD Mastery, Pred Success: 79.4%, ~27 min)
- Step 3: **Arithmetic & Logical Operators** (`Q_014`, New ZPD Mastery, Pred Success: 70.1%, ~21 min)
- Step 4: **Boolean Expressions & Truthiness** (`Q_030`, New ZPD Mastery, Pred Success: 71.2%, ~33 min)

### Sara (STU_0002) — Est. 128 mins
> Wah Sara! Aap ki speed aur concept samajhne ki ability zabardast hai, bas jaldi mein choti careless mistakes (slip=30%) ho rahi hain. Har step par 30 seconds extra code dry-run karein — aap easily 95%+ score kar sakte hain!

- Step 1: **Variables & Assignment** (`Q_005`, New ZPD Mastery, Pred Success: 80.0%, ~32 min)
- Step 2: **Primitive Data Types** (`Q_008`, New ZPD Mastery, Pred Success: 84.2%, ~32 min)
- Step 3: **Arithmetic & Logical Operators** (`Q_014`, New ZPD Mastery, Pred Success: 78.6%, ~26 min)
- Step 4: **Boolean Expressions & Truthiness** (`Q_030`, New ZPD Mastery, Pred Success: 71.0%, ~38 min)

### Bilal (STU_0003) — Est. 84 mins
> Acha start hai Bilal! Aap ka personalised roadmap ready hai (84 mins total). Chote steps mein practice karein aur agar kahin atak jayein to Socratic AI Tutor se hint zaroor lein!

- Step 1: **Variables & Assignment** (`Q_001`, New ZPD Mastery, Pred Success: 61.7%, ~21 min)
- Step 2: **Primitive Data Types** (`Q_009`, New ZPD Mastery, Pred Success: 34.6%, ~21 min)
- Step 3: **Primitive Data Types** (`Q_007`, New ZPD Mastery, Pred Success: 54.0%, ~21 min)
- Step 4: **Arithmetic & Logical Operators** (`Q_011`, New ZPD Mastery, Pred Success: 47.7%, ~21 min)

### Ayesha (STU_0004) — Est. 90 mins
> Acha start hai Ayesha! Aap ka personalised roadmap ready hai (90 mins total). Chote steps mein practice karein aur agar kahin atak jayein to Socratic AI Tutor se hint zaroor lein!

- Step 1: **Variables & Assignment** (`Q_001`, New ZPD Mastery, Pred Success: 94.0%, ~21 min)
- Step 2: **Primitive Data Types** (`Q_008`, New ZPD Mastery, Pred Success: 83.9%, ~27 min)
- Step 3: **Arithmetic & Logical Operators** (`Q_014`, New ZPD Mastery, Pred Success: 83.3%, ~21 min)
- Step 4: **Boolean Expressions & Truthiness** (`Q_026`, New ZPD Mastery, Pred Success: 86.6%, ~21 min)

## 5. LightGBM Dropout Early-Warning Report
- **PR-AUC**: `0.7677` | **ROC-AUC**: `0.7022` | **F1**: `0.6105`

### Top Global SHAP Risk Drivers
- `early_attempts_count`: mean |SHAP| = `0.8631`
- `avg_video_watch_pct`: mean |SHAP| = `0.2888`
- `avg_response_time`: mean |SHAP| = `0.2713`
- `week1_2_acc_drop`: mean |SHAP| = `0.2346`
- `failure_streak_max`: mean |SHAP| = `0.1806`
- `hint_rate`: mean |SHAP| = `0.1566`
- `early_accuracy`: mean |SHAP| = `0.1551`

### Automated Intervention Playbook
- **CRITICAL**: Immediate 1-on-1 mentor check-in call + unlock prerequisite bootcamp + UrduLish WhatsApp encouragement.
- **HIGH**: Auto-switch student to ZPD easy-win path (65-75% target) + trigger proactive Socratic AI Tutor check-in.
- **MEDIUM**: Assign targeted spaced-repetition refresher quiz + highlight key video timestamps.
- **LOW**: Maintain adaptive ZPD progression and weekly streak recognition.