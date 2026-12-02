"""
Day 5 — Task 3: FastAPI Backend Service with Role-Based Access Control (RBAC).
Roles: student, teacher, admin.
Endpoints: /health, /auth/token, /student/learning-path, /tutor/chat, /submissions/grade,
           /teacher/dashboard, /teacher/plagiarism-review
"""

import hashlib
import hmac
import json
import threading
import time
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, Depends, HTTPException, Header
from pydantic import BaseModel, Field

from week13.src.config import DATA_DIR, LEARNER_DATA_DIR, RESULTS_DIR
from week13.src.day1.concept_graph import ConceptGraph
from week13.src.day2.adaptive_engine import AdaptiveLearningEngine
from week13.src.day2.learning_path import LearningPathGenerator
from week13.src.day3.socratic_tutor import SocraticTutor
from week13.src.day4.code_grader import AutoGrader
from week13.src.day4.code_feedback import CodeFeedbackAgent
from week13.src.day4.plagiarism_detector import PlagiarismDetector


SECRET_SIGNING_KEY = b"ilm-academy-week13-rbac-signing-key"

USERS_DB = {
    "ali": {"role": "student", "student_id": "STU_0001", "name": "Ali", "ability": 0.45, "slip": 0.08},
    "sara": {"role": "student", "student_id": "STU_0002", "name": "Sara", "ability": 0.85, "slip": 0.30},
    "teacher_usman": {"role": "teacher", "name": "Prof. Usman"},
    "admin": {"role": "admin", "name": "Ilm Academy Admin"},
}


def make_token(username: str) -> str:
    user = USERS_DB[username]
    payload = f"{username}:{user['role']}:{int(time.time())}"
    sig = hmac.new(SECRET_SIGNING_KEY, payload.encode(), hashlib.sha256).hexdigest()[:16]
    return f"{payload}:{sig}"


def verify_token(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    token = authorization.split(" ", 1)[1].strip()
    parts = token.split(":")
    if len(parts) != 4:
        raise HTTPException(status_code=401, detail="Invalid token format")
    username, role, ts, sig = parts
    expected_sig = hmac.new(SECRET_SIGNING_KEY, f"{username}:{role}:{ts}".encode(), hashlib.sha256).hexdigest()[:16]
    if not hmac.compare_digest(sig, expected_sig) or username not in USERS_DB:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return {"username": username, **USERS_DB[username]}


def require_role(*allowed_roles: str):
    def _checker(user: Dict[str, Any] = Depends(verify_token)) -> Dict[str, Any]:
        if user["role"] not in allowed_roles:
            raise HTTPException(status_code=403, detail=f"Role '{user['role']}' lacks permission; requires {allowed_roles}")
        return user
    return _checker


app = FastAPI(title="Ilm Academy AI Tutor & Adaptive Learning API", version="1.0.0")

# Thread-safe lazy-initialized shared services
_SERVICES: Dict[str, Any] = {}
_SERVICES_LOCK = threading.Lock()


def get_services() -> Dict[str, Any]:
    if "ready" not in _SERVICES:
        with _SERVICES_LOCK:
            if "ready" not in _SERVICES:
                cg = ConceptGraph()
                q_path = DATA_DIR / "question_bank.json"
                questions = json.loads(q_path.read_text(encoding="utf-8")) if q_path.exists() else []
                engine = AdaptiveLearningEngine(cg, questions)
                _SERVICES["cg"] = cg
                _SERVICES["questions"] = questions
                _SERVICES["adaptive"] = engine
                _SERVICES["lp"] = LearningPathGenerator(cg, engine)
                _SERVICES["tutor"] = SocraticTutor()
                _SERVICES["grader"] = AutoGrader()
                _SERVICES["feedback"] = CodeFeedbackAgent()
                _SERVICES["plagiarism"] = PlagiarismDetector()
                _SERVICES["submissions_log"] = []
                _SERVICES["ready"] = True
    return _SERVICES


class LoginReq(BaseModel):
    username: str


class TutorChatReq(BaseModel):
    message: str
    mastery_score: float = Field(default=0.35, ge=0.0, le=1.0)
    language: str = "English"
    hint_stage: int = Field(default=1, ge=1, le=4)
    concept_id: Optional[str] = None


class CodeSubmitReq(BaseModel):
    student_id: str = "STU_0001"
    concept_id: str = "for_loops"
    code: str
    visible_tests: List[List[str]] = Field(default=[["solve([1, 2, 3])", "6"]])
    hidden_tests: List[List[str]] = Field(default=[["solve([])", "0"]])
    language: str = "English"


class PlagiarismCheckReq(BaseModel):
    student_a: str
    code_a: str
    student_b: str
    code_b: str


@app.get("/health")
def health():
    return {"status": "healthy", "service": "Ilm Academy Platform API"}


@app.post("/auth/token")
def login(req: LoginReq):
    if req.username not in USERS_DB:
        raise HTTPException(status_code=404, detail="Unknown user")
    return {"access_token": make_token(req.username), "token_type": "bearer", "user": USERS_DB[req.username]}


@app.get("/student/learning-path")
def get_learning_path(user: Dict[str, Any] = Depends(require_role("student", "teacher", "admin"))):
    svc = get_services()
    sid = user.get("student_id", "STU_0001")
    mastery_file = LEARNER_DATA_DIR / "student_mastery.json"
    mastery_all = json.loads(mastery_file.read_text(encoding="utf-8")) if mastery_file.exists() else {}
    stu_m = mastery_all.get(sid, {"variables": 0.9, "for_loops": 0.85, "functions_basics": 0.35})
    return svc["lp"].build_path(
        student_id=sid,
        student_name=user.get("name", "Student"),
        student_mastery=stu_m,
        student_ability=user.get("ability", 0.3),
        slip_rate=user.get("slip", 0.1),
        steps=5,
    )


@app.post("/tutor/chat")
def tutor_chat(req: TutorChatReq, user: Dict[str, Any] = Depends(require_role("student", "teacher", "admin"))):
    svc = get_services()
    return svc["tutor"].respond(
        student_message=req.message,
        mastery_score=req.mastery_score,
        language=req.language,
        hint_stage=req.hint_stage,
        concept_id=req.concept_id,
    )


@app.post("/submissions/grade")
def grade_submission(req: CodeSubmitReq, user: Dict[str, Any] = Depends(require_role("student", "teacher", "admin"))):
    svc = get_services()
    vis = [(a, b) for a, b in req.visible_tests]
    hid = [(a, b) for a, b in req.hidden_tests]
    grade = svc["grader"].grade_submission(req.code, vis, hid, max_marks=10.0)
    fb = svc["feedback"].generate_feedback(req.code, grade, concept_id=req.concept_id, language=req.language)
    record = {"student_id": req.student_id, "concept_id": req.concept_id, "grade": grade, "feedback": fb}
    svc["submissions_log"].append(record)
    return record


@app.get("/teacher/dashboard")
def teacher_dashboard(user: Dict[str, Any] = Depends(require_role("teacher", "admin"))):
    eda_file = RESULTS_DIR / "day1_eda_summary.json"
    drop_file = LEARNER_DATA_DIR / "dropout_predictions.json"
    calib_file = RESULTS_DIR / "day3_difficulty_calibration.json"
    eval_file = RESULTS_DIR / "day3_tutor_eval.json"
    return {
        "teacher": user["name"],
        "eda_summary": json.loads(eda_file.read_text(encoding="utf-8")) if eda_file.exists() else {},
        "high_risk_students": [
            s for s in (json.loads(drop_file.read_text(encoding="utf-8")) if drop_file.exists() else [])
            if s["risk_level"] in ("CRITICAL", "HIGH")
        ][:15],
        "question_bank_health": json.loads(calib_file.read_text(encoding="utf-8")) if calib_file.exists() else {},
        "tutor_safety_metrics": json.loads(eval_file.read_text(encoding="utf-8")) if eval_file.exists() else {},
        "recent_submissions_count": len(get_services()["submissions_log"]),
    }


@app.post("/teacher/plagiarism-review")
def plagiarism_review(req: PlagiarismCheckReq, user: Dict[str, Any] = Depends(require_role("teacher", "admin"))):
    svc = get_services()
    return svc["plagiarism"].compare_pair(req.student_a, req.code_a, req.student_b, req.code_b)
