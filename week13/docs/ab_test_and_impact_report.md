# Week 13 Day 5: Impact Evaluation & Randomized A/B Test Design
**Client**: Ilm Academy (8,000 Students | 3,000 Weekly Coding Submissions)

## 1. Platform Impact Summary (Adaptive AI Platform vs Fixed Curriculum)

| Outcome Metric | Fixed Curriculum (Status Quo) | Adaptive AI Platform | Net Impact |
| :--- | :---: | :---: | :---: |
| **Avg Concepts Mastered (30 steps)** | 4.72 | **8.84** | **1.87x faster mastery** |
| **Normalized Learning Gain** | 0.262 | **0.491** | Significant positive gain |
| **Est. Time to 10 Mastered Concepts** | 25.4 hrs | **13.6 hrs** | Accelerated time-to-mastery |
| **Simulation Dropout Rate** | 49.0% | **9.5%** | **-39.5 pts reduction** |
| **Teacher Grading Effort / Week** | 300.0 hrs | **45.0 hrs** | **255.0 hrs/wk saved** |

## 2. Production A/B Test Design
- **Hypothesis**: H1: Adaptive ZPD path + Socratic AI Tutor reduces Week-4 dropout by >= 8 percentage points and increases mastery gain vs fixed curriculum.
- **Randomization**: Cohort-stratified Student-ID randomization (50% Control Fixed, 50% Treatment Adaptive+Tutor) with Discord/WhatsApp channel isolation to prevent cross-arm spillover.
- **Power Calculation ($lpha=0.05$, Power=$0.80$, MDE=$8\%$ pts)**: **592 students per arm (1184 total)** over 6 weeks.
- **Primary Metrics**: Week-4 Retention Rate, Post-test Normalized Learning Gain
- **Safety Guardrails**: Tutor Answer Leakage Rate (must stay 0.0%), Sandbox Incident Rate (0), P95 Submission Latency (< 3s)
- **Statistical Analysis**: Two-proportion z-test for dropout; Mann-Whitney U / ANCOVA controlling for baseline diagnostic score for learning gain.