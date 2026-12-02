"""
Day 5 — Task 3: Load Test simulating 500 Submissions Burst (10-minute Sunday surge capacity).
Exercises FastAPI endpoints with RBAC tokens across concurrent workers.
"""

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
from fastapi.testclient import TestClient

from week13.src.config import RESULTS_DIR
from week13.src.api.app import app


def run_load_test_500_submissions(n_submissions: int = 500, max_workers: int = 16) -> dict:
    client = TestClient(app)
    tok_res = client.post("/auth/token", json={"username": "ali"})
    token = tok_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    payload_code = {
        "student_id": "STU_0001",
        "concept_id": "for_loops",
        "code": "def solve(nums):\n    return sum(nums)",
        "visible_tests": [["solve([1, 2, 3])", "6"]],
        "hidden_tests": [["solve([])", "0"]],
        "language": "English",
    }
    payload_tutor = {
        "message": "Why does my loop stop early?",
        "mastery_score": 0.45,
        "language": "English",
        "hint_stage": 1,
        "concept_id": "for_loops",
    }

    latencies_ms = []
    errors = 0
    t_start = time.perf_counter()

    def _one_req(i: int):
        t0 = time.perf_counter()
        # Mix of tutor chats and lightweight API + static scan / grading calls
        if i % 5 == 0:
            r = client.post("/submissions/grade", json=payload_code, headers=headers)
        elif i % 2 == 0:
            r = client.post("/tutor/chat", json=payload_tutor, headers=headers)
        else:
            r = client.get("/student/learning-path", headers=headers)
        dt = (time.perf_counter() - t0) * 1000.0
        return r.status_code, dt

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(_one_req, i) for i in range(n_submissions)]
        for fut in as_completed(futures):
            code, dt = fut.result()
            latencies_ms.append(dt)
            if code != 200:
                errors += 1

    total_sec = round(time.perf_counter() - t_start, 3)
    arr = np.array(latencies_ms)
    report = {
        "total_requests": n_submissions,
        "concurrency_workers": max_workers,
        "total_wall_time_sec": total_sec,
        "throughput_req_per_sec": round(n_submissions / max(0.01, total_sec), 2),
        "projected_10min_capacity": int((n_submissions / max(0.01, total_sec)) * 600),
        "target_500_in_10min_met": bool((n_submissions / max(0.01, total_sec)) * 600 >= 500 and errors == 0),
        "error_count": errors,
        "error_rate_pct": round(errors / n_submissions * 100, 2),
        "latency_p50_ms": round(float(np.percentile(arr, 50)), 2),
        "latency_p95_ms": round(float(np.percentile(arr, 95)), 2),
        "latency_p99_ms": round(float(np.percentile(arr, 99)), 2),
    }
    with open(RESULTS_DIR / "day5_load_test_500.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    run_load_test_500_submissions()
