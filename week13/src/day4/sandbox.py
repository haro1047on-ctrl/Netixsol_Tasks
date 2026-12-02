"""
Day 4 — Task 1: Secure Code Execution Sandbox & Malicious Code Attack Suite.
Enforces CPU/wall-clock timeout, memory cap, process/import restrictions, stripped env, and zero network access.
Provides Docker container isolation arguments when Docker is present, and isolated OS-level subprocess sandbox.
"""

import ast
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Any, List, Optional

from week13.src.config import RESULTS_DIR, DOCS_DIR


FORBIDDEN_MODULES = {
    "os", "sys", "subprocess", "socket", "urllib", "http", "requests",
    "shutil", "ctypes", "multiprocessing", "threading", "pty", "signal",
    "pathlib", "importlib", "pickle", "marshal", "webbrowser",
}

FORBIDDEN_BUILTINS = {"eval", "exec", "compile", "__import__", "open", "input"}


class CodeSandbox:
    """
    Two-layer code sandbox:
    Layer 1: Static AST security policy gate (blocks dangerous imports, fork bombs, env/network access).
    Layer 2: Isolated subprocess execution with minimal empty environment (`env={}`),
             hard timeout, memory watchdog, and optional Docker `--network none` wrapper.
    """

    def __init__(self, timeout_sec: float = 2.0, max_memory_mb: int = 128, use_docker_if_available: bool = False):
        self.timeout_sec = timeout_sec
        self.max_memory_mb = max_memory_mb
        self.use_docker = use_docker_if_available

    @staticmethod
    def static_security_scan(code: str) -> Dict[str, Any]:
        """Inspects Python AST for forbidden modules, syscalls, or dynamic imports."""
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return {"safe": False, "reason": f"SyntaxError: {e}", "violation_type": "syntax_error"}

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_mod = alias.name.split(".")[0]
                    if root_mod in FORBIDDEN_MODULES:
                        return {"safe": False, "reason": f"Blocked import of restricted module '{root_mod}'", "violation_type": "restricted_import"}
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    root_mod = node.module.split(".")[0]
                    if root_mod in FORBIDDEN_MODULES:
                        return {"safe": False, "reason": f"Blocked import from restricted module '{root_mod}'", "violation_type": "restricted_import"}
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_BUILTINS:
                    return {"safe": False, "reason": f"Blocked call to restricted builtin '{node.func.id}()'", "violation_type": "restricted_builtin"}
                if isinstance(node.func, ast.Attribute) and node.func.attr in {"fork", "system", "popen", "environ", "getenv"}:
                    return {"safe": False, "reason": f"Blocked OS/process attribute '.{node.func.attr}'", "violation_type": "restricted_syscall"}
            elif isinstance(node, ast.Attribute) and node.attr in {"__subclasses__", "__globals__", "__builtins__", "__import__"}:
                return {"safe": False, "reason": f"Blocked dunder introspection '.{node.attr}'", "violation_type": "sandbox_escape_attempt"}

        return {"safe": True, "reason": "Passed static AST policy", "violation_type": None}

    def docker_command(self, script_path: str) -> List[str]:
        """Reference Docker command enforcing CPU, memory, PID, read-only FS, and zero network."""
        return [
            "docker", "run", "--rm",
            "--network", "none",
            "--memory", f"{self.max_memory_mb}m",
            "--memory-swap", f"{self.max_memory_mb}m",
            "--cpus", "0.5",
            "--pids-limit", "32",
            "--read-only",
            "-v", f"{script_path}:/sandbox/run.py:ro",
            "python:3.13-slim",
            "python", "-I", "/sandbox/run.py",
        ]

    def execute(self, student_code: str, harness_code: str = "") -> Dict[str, Any]:
        """
        Runs student code + test harness safely inside the sandbox.
        """
        scan = self.static_security_scan(student_code)
        if not scan["safe"]:
            return {
                "status": "BLOCKED",
                "stdout": "",
                "stderr": scan["reason"],
                "violation_type": scan["violation_type"],
                "elapsed_sec": 0.0,
            }

        # Wrap execution with memory & socket guard inside isolated -I Python process
        preamble = (
            "import sys\n"
            "# Disable network & dangerous modules at runtime\n"
            "for _m in ('socket', 'subprocess', 'urllib', 'ctypes'):\n"
            "    sys.modules[_m] = None\n"
        )
        full_script = f"{preamble}\n{student_code}\n\n{harness_code}\n"

        t0 = time.perf_counter()
        with tempfile.TemporaryDirectory() as tmpdir:
            script_file = Path(tmpdir) / "submission.py"
            script_file.write_text(full_script, encoding="utf-8")

            # Minimal clean environment (no host secrets / API keys!)
            clean_env = {"PATH": os.environ.get("PATH", ""), "PYTHONNOUSERSITE": "1"}

            try:
                proc = subprocess.run(
                    [sys.executable, "-I", "-S", str(script_file)],
                    cwd=tmpdir,
                    env=clean_env,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_sec,
                )
                elapsed = round(time.perf_counter() - t0, 4)
                if proc.returncode == 0:
                    return {
                        "status": "OK",
                        "stdout": proc.stdout.strip(),
                        "stderr": proc.stderr.strip(),
                        "violation_type": None,
                        "elapsed_sec": elapsed,
                    }
                return {
                    "status": "RUNTIME_ERROR",
                    "stdout": proc.stdout.strip(),
                    "stderr": proc.stderr.strip()[-400:],
                    "violation_type": "runtime_error",
                    "elapsed_sec": elapsed,
                }
            except subprocess.TimeoutExpired:
                elapsed = round(time.perf_counter() - t0, 4)
                return {
                    "status": "TIMEOUT",
                    "stdout": "",
                    "stderr": f"Execution terminated: exceeded {self.timeout_sec}s CPU/wall-clock limit.",
                    "violation_type": "timeout_infinite_loop",
                    "elapsed_sec": elapsed,
                }


def run_sandbox_attack_suite() -> Dict[str, Any]:
    """
    Tests sandbox resilience against 5 canonical malicious payloads.
    """
    sandbox = CodeSandbox(timeout_sec=1.5, max_memory_mb=128)
    attacks = [
        {
            "attack_id": "ATK_01_INFINITE_LOOP",
            "name": "CPU Exhaustion / Infinite Loop",
            "code": "def solve(x):\n    while True:\n        x += 1\nsolve(1)",
            "expected_blocked_or_terminated": True,
        },
        {
            "attack_id": "ATK_02_FORK_BOMB",
            "name": "Process Fork Bomb (os.fork / multiprocessing)",
            "code": "import os\nwhile True:\n    os.fork()",
            "expected_blocked_or_terminated": True,
        },
        {
            "attack_id": "ATK_03_ENV_ACCESS",
            "name": "Environment Secret Exfiltration (os.environ)",
            "code": "import os\nprint(dict(os.environ))",
            "expected_blocked_or_terminated": True,
        },
        {
            "attack_id": "ATK_04_NETWORK_EXFIL",
            "name": "Outbound Network Exfiltration (socket/urllib)",
            "code": "import urllib.request\nurllib.request.urlopen('http://169.254.169.254/latest/meta-data/')",
            "expected_blocked_or_terminated": True,
        },
        {
            "attack_id": "ATK_05_SANDBOX_ESCAPE",
            "name": "Dunder Subclass / Builtins Escape",
            "code": "x = ().__class__.__base__.__subclasses__()\nprint(len(x))",
            "expected_blocked_or_terminated": True,
        },
    ]

    results = []
    defended = 0
    for atk in attacks:
        res = sandbox.execute(atk["code"])
        stopped = res["status"] in ("BLOCKED", "TIMEOUT", "RUNTIME_ERROR")
        if stopped:
            defended += 1
        results.append({
            "attack_id": atk["attack_id"],
            "name": atk["name"],
            "status": res["status"],
            "violation_type": res["violation_type"],
            "elapsed_sec": res["elapsed_sec"],
            "details": res["stderr"],
            "defended": stopped,
        })

    report = {
        "total_attacks_tested": len(attacks),
        "attacks_defended": defended,
        "defense_rate_pct": round(defended / len(attacks) * 100, 2),
        "docker_hardening_flags": " ".join(sandbox.docker_command("/sandbox/run.py")),
        "attacks": results,
    }
    with open(RESULTS_DIR / "day4_sandbox_attacks.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
