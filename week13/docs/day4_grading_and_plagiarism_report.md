# Week 13 Day 4: Auto-Grading, Code Feedback, Rubric Kappa & Plagiarism Report

## 1. Test-Based Auto-Grader vs Teacher Marks (50 Submissions)
- **Pearson r**: `0.9481` | **MAE**: `0.67 / 10` | **Within 1.0 mark**: `80.0%`

## 2. Sample AI Code Feedback (Ruff + Radon + Lesson Link, Zero Solution Leakage)
- **Score**: 5.0 / 10.0
- **Failure Explanation**: Your code passed basic visible checks but failed a hidden edge case (RUNTIME_ERROR). Think about empty inputs, negative numbers, or boundary indices.
- **Code Quality**: Ruff warnings=0, Cyclomatic Complexity=3, Maintainability Index=74.61
- **Single Improvement**: Add an explicit guard check at the start of your function for edge inputs (empty list/zero/negative) and trace the loop state line by line.
- **Lesson Link**: Lesson L04 (While Loops, For Loops & Loop Control) @ 02:40–05:10 [https://ilmacademy.pk/courses/python/L04?t=02m40s]

## 3. Written Answer Rubric Grading (Kappa & Bias Audit)
- **Quadratic Weighted Kappa vs Human 1**: `0.9124`
- **Quadratic Weighted Kappa vs Human 2**: `0.9098`
- **Bias Audit (English vs UrduLish)**: `PASS (Fair across English & UrduLish)` (gap=0.1)

## 4. MOSS-Style AST + Embedding Plagiarism Detection (Flag-Only Policy)
- **Policy**: `Flag only for teacher inspection — NEVER auto-punish`
- **Precision**: `1.0` | **Recall**: `1.0` | **F1**: `1.0`