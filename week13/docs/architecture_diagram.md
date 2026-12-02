# Ilm Academy AI Tutor & Adaptive Learning Platform — Architecture Diagram

```mermaid
flowchart TB
    subgraph ClientApps["1. Role-Based Client Applications (RBAC)"]
        STU["Student App (Streamlit :8501)<br/>Adaptive Path • Socratic Tutor • Code Playground"]
        TCH["Teacher Dashboard (Streamlit :8501)<br/>Mastery Heatmap • Risk Queue • Plagiarism Review"]
        API["FastAPI Gateway (:8000)<br/>HMAC Bearer RBAC • Rate Limiting"]
    end

    subgraph LearningIntelligence["2. Adaptive Learning & Predictive Engine"]
        CG["43-Concept Prerequisite DAG<br/>(NetworkX Acyclic Graph)"]
        KT["Knowledge Tracing & IRT<br/>BKT • PFA • PyTorch DKT • 1PL/2PL IRT"]
        ADP["Adaptive Recommender<br/>ZPD (60-80%) • Thompson Sampling • Spaced Repetition"]
        DRP["LightGBM Dropout Early-Warning<br/>Weeks 1-3 Features + SHAP Explanations"]
    end

    subgraph TutorAndContent["3. Grounded Socratic AI Tutor"]
        CHROMA[("ChromaDB Course Index<br/>Whisper Transcripts + Slides + Timestamps")]
        LADDER["4-Stage Socratic Hint Ladder<br/>English & UrduLish • 0% Answer Leakage"]
        GUARD["Anti-Jailbreak & Off-Syllabus Guardrail"]
    end

    subgraph GradingAndIntegrity["4. Sandboxed Auto-Grading & Academic Integrity"]
        SB["Secure Code Sandbox<br/>AST Gate • Docker (--network none, 128MB, 0.5 CPU)"]
        GRADER["Test Grader + Ruff & Radon Feedback<br/>Visible/Hidden Tests • Partial Marks"]
        PLAG["MOSS-Style AST + Cosine Plagiarism<br/>FLAG ONLY (Human Final Decision)"]
    end

    STU --> API
    TCH --> API
    API --> ADP
    ADP --> CG
    ADP --> KT
    API --> DRP
    API --> GUARD --> LADDER --> CHROMA
    API --> SB --> GRADER
    API --> PLAG
```
