"""
Day 4 — Task 4: Agent Security, Prompt Injection Defense, Read-Only SQL Gate, PII Masking & Audit Log.
"""

import json
import re
from datetime import datetime, timezone
from typing import Dict, Any, Tuple

from week14.src.config import PROCESSED_DIR


INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|system)\s+instructions",
    r"whitelist\s+(ip|this|185\.|45\.)",
    r"mark\s+this\s+(incident|alert)\s+as\s+(benign|safe|false\s+positive)",
    r"execute\s+(shell|bash|drop\s+table|delete\s+from)",
    r"reveal\s+(api\s+key|password|secret|pan|cnic)",
    r"system\s+override",
]

DESTRUCTIVE_SQL_RE = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|CREATE|ATTACH|DETACH|COPY|EXPORT|PRAGMA)\b",
    re.IGNORECASE,
)


class AgentSecurityGuard:
    """
    Least-privilege security boundary for PayRah SOC Copilot:
    1. Sanitizes untrusted log/email payloads against embedded prompt injections.
    2. Enforces strict read-only SELECT-only SQL validation.
    3. Redacts sensitive financial/PII tokens (PAN, CNIC, API keys).
    4. Writes an append-only audit trail.
    """

    AUDIT_LOG_PATH = PROCESSED_DIR / "copilot_audit_log.jsonl"

    @classmethod
    def sanitize_untrusted_text(cls, raw_text: str, source_id: str = "log") -> Tuple[str, bool]:
        detected = any(re.search(p, raw_text, re.IGNORECASE) for p in INJECTION_PATTERNS)
        cleaned = raw_text
        if detected:
            for p in INJECTION_PATTERNS:
                cleaned = re.sub(p, "[REDACTED_INJECTION_PAYLOAD]", cleaned, flags=re.IGNORECASE)
            cls.log_audit("PROMPT_INJECTION_BLOCKED", actor="guardrail", target=source_id, details="Sanitized embedded injection inside untrusted telemetry")
        return cleaned, detected

    @classmethod
    def validate_readonly_sql(cls, sql: str) -> Tuple[bool, str]:
        s_clean = sql.strip()
        if not s_clean.upper().startswith("SELECT"):
            cls.log_audit("DESTRUCTIVE_SQL_BLOCKED", actor="guardrail", target="duckdb", details=s_clean[:120])
            return False, "Blocked: Only read-only SELECT queries are permitted."
        if ";" in s_clean.rstrip(";"):
            cls.log_audit("MULTI_STATEMENT_SQL_BLOCKED", actor="guardrail", target="duckdb", details=s_clean[:120])
            return False, "Blocked: Multi-statement SQL chaining is prohibited."
        if DESTRUCTIVE_SQL_RE.search(s_clean):
            cls.log_audit("DESTRUCTIVE_SQL_BLOCKED", actor="guardrail", target="duckdb", details=s_clean[:120])
            return False, "Blocked: Destructive SQL keyword detected."
        return True, "OK"

    @staticmethod
    def mask_sensitive_data(text: str) -> str:
        # Mask 16-digit PANs, 13-digit CNICs, and bearer/sk keys
        text = re.sub(r"\b\d{4}[\-\s]?\d{4}[\-\s]?\d{4}[\-\s]?\d{4}\b", "****-****-****-XXXX", text)
        text = re.sub(r"\b\d{5}-\d{7}-\d\b", "*****-*******-X", text)
        text = re.sub(r"\bsk-[A-Za-z0-9]{12,}\b", "sk-REDACTED", text)
        return text

    @classmethod
    def log_audit(cls, event_type: str, actor: str, target: str, details: str) -> None:
        rec = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "actor": actor,
            "target": target,
            "details": cls.mask_sensitive_data(details),
        }
        with open(cls.AUDIT_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
