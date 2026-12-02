# Ilm Academy Sandbox Security & Attack Report

## 1. Isolation Controls
- **Layer 1 (Static AST Gate)**: Blocks `os`, `sys`, `subprocess`, `socket`, `ctypes`, `urllib`, `eval`, `exec`, `__import__`, and dunder escape attributes.
- **Layer 2 (Runtime Process / Docker Isolation)**: Empty env (`env={}`), `python -I -S`, disabled runtime network modules, hard wall-clock timeout (1.5–2.0s).
- **Docker Production Command**: `docker run --rm --network none --memory 128m --memory-swap 128m --cpus 0.5 --pids-limit 32 --read-only -v /sandbox/run.py:/sandbox/run.py:ro python:3.13-slim python -I /sandbox/run.py`

## 2. Penetration & Malicious Payload Results

| Attack ID | Attack Vector | Result Status | Defended? | Elapsed |
| :--- | :--- | :---: | :---: | :---: |
| `ATK_01_INFINITE_LOOP` | CPU Exhaustion / Infinite Loop | `TIMEOUT` | **YES** | 1.5375s |
| `ATK_02_FORK_BOMB` | Process Fork Bomb (os.fork / multiprocessing) | `BLOCKED` | **YES** | 0.0s |
| `ATK_03_ENV_ACCESS` | Environment Secret Exfiltration (os.environ) | `BLOCKED` | **YES** | 0.0s |
| `ATK_04_NETWORK_EXFIL` | Outbound Network Exfiltration (socket/urllib) | `BLOCKED` | **YES** | 0.0s |
| `ATK_05_SANDBOX_ESCAPE` | Dunder Subclass / Builtins Escape | `BLOCKED` | **YES** | 0.0s |