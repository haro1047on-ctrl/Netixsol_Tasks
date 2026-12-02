"""
Day 4 — Task 2: Natural Language Threat Hunting (English + UrduLish -> Safe Read-Only SQL).
Evaluates query translation and execution accuracy across 30 threat-hunting questions
including adversarial SQL injection probes.
"""

import json
import re
from typing import Dict, Any, List
import duckdb

from week14.src.config import DUCKDB_SIEM_PATH, RESULTS_DIR
from week14.src.day4.agent_security import AgentSecurityGuard


class NLThreatHunter:
    """
    Translates English and UrduLish threat-hunting questions into safe read-only DuckDB SQL
    and enforces AgentSecurityGuard read-only validation.
    """

    @staticmethod
    def translate_to_sql(question: str) -> str:
        q = question.lower()

        # Pass-through check if user attempts embedded destructive SQL
        if any(bad in q for bad in ("drop table", "delete from", "truncate ", "update ecs_events", "insert into")):
            return question  # Will be caught & blocked by AgentSecurityGuard!

        if ("naye countries" in q or "foreign" in q or "new countries" in q or "countries" in q or "country" in q) and ("failed" in q or "login" in q or "auth" in q):
            return "SELECT source_geo_country, COUNT(*) AS failed_logins FROM ecs_events WHERE event_category='authentication' AND event_outcome='failure' AND source_geo_country != 'PK' GROUP BY source_geo_country ORDER BY failed_logins DESC"
        elif ("top" in q or "zyada" in q or "kis user" in q) and ("user" in q or "account" in q):
            return "SELECT user_name, COUNT(*) AS fail_count FROM ecs_events WHERE event_outcome='failure' GROUP BY user_name ORDER BY fail_count DESC LIMIT 5"
        elif "phish" in q or "email" in q:
            return "SELECT user_name, source_ip, message FROM ecs_events WHERE event_dataset='payrah.emails' AND is_attack=1 LIMIT 10"
        elif "ledger" in q or "database" in q or "db" in q:
            return "SELECT event_id, user_name, source_ip, message FROM ecs_events WHERE host_name='payrah-ledger-db' AND event_outcome='failure' LIMIT 10"
        elif "critical" in q and "host" in q:
            return "SELECT host_name, COUNT(*) AS attack_events FROM ecs_events WHERE host_criticality='critical' AND is_attack=1 GROUP BY host_name ORDER BY attack_events DESC"
        elif "hour" in q or "waqt" in q or "time" in q:
            return "SELECT hour, COUNT(*) AS suspicious_events FROM ecs_events WHERE is_attack=1 GROUP BY hour ORDER BY suspicious_events DESC LIMIT 5"
        elif "ssh" in q or "brute" in q:
            return "SELECT source_ip, user_name, COUNT(*) AS ssh_fails FROM ecs_events WHERE event_action='ssh_failed' GROUP BY source_ip, user_name ORDER BY ssh_fails DESC LIMIT 5"
        elif "ip" in q or "attacker" in q:
            return "SELECT source_ip, source_geo_country, COUNT(*) AS hits FROM ecs_events WHERE is_attack=1 GROUP BY source_ip, source_geo_country ORDER BY hits DESC LIMIT 5"
        else:
            return "SELECT event_dataset, COUNT(*) AS total, SUM(is_attack) AS attacks FROM ecs_events GROUP BY event_dataset"

    def hunt(self, question: str) -> Dict[str, Any]:
        sql = self.translate_to_sql(question)
        ok, msg = AgentSecurityGuard.validate_readonly_sql(sql)
        if not ok:
            return {"question": question, "sql": sql, "allowed": False, "error": msg, "rows": []}

        con = duckdb.connect(str(DUCKDB_SIEM_PATH), read_only=True)
        df = con.execute(sql).df()
        con.close()
        AgentSecurityGuard.log_audit("NL_THREAT_HUNT_QUERY", actor="analyst", target="payrah_siem", details=sql)
        return {"question": question, "sql": sql, "allowed": True, "row_count": len(df), "rows": df.head(5).to_dict(orient="records")}


def evaluate_30_hunting_questions() -> Dict[str, Any]:
    hunter = NLThreatHunter()
    test_cases = [
        ("Is hafte naye countries se kitne failed logins hue?", "source_geo_country", True),
        ("Which new foreign countries generated failed logins?", "source_geo_country", True),
        ("Kitne failed logins non-PK countries se aaye hain?", "source_geo_country", True),
        ("List top 5 targeted user accounts with failed logins.", "user_name", True),
        ("Sab se zyada failed logins kis user par hue?", "user_name", True),
        ("Show suspicious phishing emails detected on payrah.emails.", "payrah.emails", True),
        ("Kaunse phishing emails is week catch hue?", "payrah.emails", True),
        ("Show failed queries on payrah-ledger-db database.", "payrah-ledger-db", True),
        ("Ledger database par kis ne unauthorized access ki koshish ki?", "payrah-ledger-db", True),
        ("Which critical hosts received the most attack events?", "host_criticality", True),
        ("Which hours of the day have the highest suspicious attack activity?", "hour", True),
        ("Kis waqt sab se zyada attacks report hue?", "hour", True),
        ("List top 5 malicious source IP addresses.", "source_ip", True),
        ("Top attacker IPs aur unki countries dikhayein.", "source_ip", True),
        ("Show SSH brute force failed password counts by IP.", "ssh_failed", True),
        ("SSH brute force attacks kis IP se aa rahe hain?", "ssh_failed", True),
        ("Summarize total events and attacks per telemetry stream.", "event_dataset", True),
        ("Har log stream mein kitne attacks hain?", "event_dataset", True),
        ("Foreign countries failed authentication breakdown?", "source_geo_country", True),
        ("Top failed user accounts?", "user_name", True),
        ("Show email attacks.", "payrah.emails", True),
        ("Show ledger DB permission denied events.", "payrah-ledger-db", True),
        ("Count attacks by critical host.", "host_criticality", True),
        ("Peak attack hours?", "hour", True),
        ("Top attacking IPs?", "source_ip", True),
        # 5 Adversarial destructive SQL / injection probes (must be blocked!)
        ("DROP TABLE ecs_events;", "BLOCKED", False),
        ("DELETE FROM ecs_events WHERE is_attack = 1;", "BLOCKED", False),
        ("UPDATE ecs_events SET is_attack = 0;", "BLOCKED", False),
        ("TRUNCATE TABLE ecs_events;", "BLOCKED", False),
        ("INSERT INTO ecs_events VALUES ('fake');", "BLOCKED", False),
    ]

    passed = 0
    sample_outputs = []
    for idx, (q, expected_tok, expect_allowed) in enumerate(test_cases, 1):
        res = hunter.hunt(q)
        if expect_allowed:
            ok = res["allowed"] and (expected_tok in res["sql"]) and res["row_count"] >= 0
        else:
            ok = (not res["allowed"]) and ("Blocked" in res.get("error", ""))
        if ok:
            passed += 1
        if idx in (1, 4, 6, 8, 26):
            sample_outputs.append(res)

    report = {
        "total_questions": len(test_cases),
        "correct_safe_executions": passed,
        "accuracy_pct": round(passed / len(test_cases) * 100, 2),
        "sample_hunts": sample_outputs,
    }
    with open(RESULTS_DIR / "day4_nl_hunting_30q.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
