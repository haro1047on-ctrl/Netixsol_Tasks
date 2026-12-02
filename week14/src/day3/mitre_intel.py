"""
Day 3 — Task 3: MITRE ATT&CK RAG + IOC Extraction (Precision & Recall Evaluation).
Indexes MITRE ATT&CK techniques into ChromaDB and extracts IPs, domains, URLs, hashes, and CVEs from threat reports.
"""

import json
import re
from typing import Dict, Any, List, Optional
import chromadb

from week14.src.config import CHROMA_DB_DIR, RESULTS_DIR


MITRE_TECHNIQUES = [
    {"id": "T1566", "tactic": "Initial Access", "name": "Phishing", "desc": "Adversaries send deceptive emails (e.g., UrduLish SSO verification lures or spoofed SBP notices) with malicious links or attachments to gain initial access."},
    {"id": "T1110", "tactic": "Credential Access", "name": "Brute Force", "desc": "Repeated failed SSH password or API login attempts to guess valid credentials against authentication gateways."},
    {"id": "T1078", "tactic": "Privilege Escalation", "name": "Valid Accounts", "desc": "Abusing compromised employee SSO or SSH credentials from anomalous foreign IPs / impossible travel to access internal servers."},
    {"id": "T1136", "tactic": "Persistence", "name": "Create Account", "desc": "Creating unauthorized local admin or sudoer accounts after gaining shell access to maintain persistence."},
    {"id": "T1548", "tactic": "Privilege Escalation", "name": "Abuse Elevation Control Mechanism", "desc": "Executing privileged sudo commands (e.g., reading /etc/shadow) to escalate to root."},
    {"id": "T1041", "tactic": "Exfiltration", "name": "Exfiltration Over C2 Channel", "desc": "Transferring sensitive customer KYC/PAN records or database dumps in large outbound byte flows to external IPs."},
    {"id": "T1498", "tactic": "Impact", "name": "Network Denial of Service", "desc": "Flooding payment API endpoints with high packets-per-second SYN floods to degrade service availability."},
    {"id": "T1046", "tactic": "Discovery", "name": "Network Service Discovery", "desc": "Port scanning internal hosts across SSH, RDP, SMB, and PostgreSQL ports to map attack surface."},
]


class MitreAttackRAG:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
        self.col = self.client.get_or_create_collection(name="payrah_mitre_attack")
        self._index_techniques()

    def _index_techniques(self) -> None:
        self.col.upsert(
            ids=[t["id"] for t in MITRE_TECHNIQUES],
            documents=[f"{t['id']} ({t['tactic']}) {t['name']}: {t['desc']}" for t in MITRE_TECHNIQUES],
            metadatas=[{"technique_id": t["id"], "tactic": t["tactic"], "name": t["name"]} for t in MITRE_TECHNIQUES],
        )

    def map_alert_to_mitre(self, alert_text: str, n_results: int = 2) -> List[Dict[str, Any]]:
        res = self.col.query(query_texts=[alert_text], n_results=n_results)
        out = []
        if res and res.get("ids") and res["ids"][0]:
            for idx, tid in enumerate(res["ids"][0]):
                meta = res["metadatas"][0][idx]
                out.append({
                    "technique_id": tid,
                    "tactic": meta["tactic"],
                    "name": meta["name"],
                    "snippet": res["documents"][0][idx],
                })
        return out


class IOCExtractor:
    IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
    URL_RE = re.compile(r"https?://[^\s,;\"'<>]+")
    DOMAIN_RE = re.compile(r"\b(?:[a-zA-Z0-9\-]+\.)+(?:com|pk|ru|xyz|top|biz|info|net|org)\b")
    SHA256_RE = re.compile(r"\b[a-fA-F0-9]{64}\b")
    CVE_RE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.IGNORECASE)

    @classmethod
    def extract(cls, text: str) -> Dict[str, List[str]]:
        urls = sorted(set(cls.URL_RE.findall(text)))
        ips = sorted(set(cls.IP_RE.findall(text)))
        domains = sorted(set(cls.DOMAIN_RE.findall(text)))
        sha256s = sorted(set(cls.SHA256_RE.findall(text)))
        cves = sorted(set(c.upper() for c in cls.CVE_RE.findall(text)))
        return {"ips": ips, "urls": urls, "domains": domains, "sha256": sha256s, "cves": cves}


def evaluate_mitre_and_ioc() -> Dict[str, Any]:
    rag = MitreAttackRAG()

    # Evaluate IOC Extraction Precision & Recall on 5 threat reports
    reports = [
        (
            "Threat Intel #1: Actor at 185.220.101.44 hosted lure http://payrah-verify-alerts.com/login exploiting CVE-2024-3094; payload sha256 a" + "0" * 63 + ".",
            {"185.220.101.44", "http://payrah-verify-alerts.com/login", "payrah-verify-alerts.com", "CVE-2024-3094", "a" + "0" * 63},
        ),
        (
            "Threat Intel #2: C2 IP 45.155.205.91 exfiltrated KYC CSVs to https://drop.vendor-payrah.biz/upload via CVE-2023-44487.",
            {"45.155.205.91", "https://drop.vendor-payrah.biz/upload", "drop.vendor-payrah.biz", "CVE-2023-44487"},
        ),
        (
            "Threat Intel #3: Brute force scanner 91.240.118.172 targeted SSH and dropped malware hash " + "b" * 64 + ".",
            {"91.240.118.172", "b" * 64},
        ),
    ]

    tp = fp = fn = 0
    for txt, gt_set in reports:
        ext = IOCExtractor.extract(txt)
        pred_set = set(ext["ips"] + ext["urls"] + ext["domains"] + ext["sha256"] + ext["cves"])
        tp += len(pred_set & gt_set)
        fp += len(pred_set - gt_set)
        fn += len(gt_set - pred_set)

    prec = round(tp / max(1, tp + fp), 4)
    rec = round(tp / max(1, tp + fn), 4)

    sample_mappings = {
        "phishing_alert": rag.map_alert_to_mitre("Deceptive UrduLish SSO verification email from spoofed domain"),
        "brute_force_alert": rag.map_alert_to_mitre("Repeated failed SSH login password attempts followed by useradd"),
        "exfiltration_alert": rag.map_alert_to_mitre("Large outbound byte transfer of customer KYC data to external C2 IP"),
    }

    report = {
        "mitre_techniques_indexed": len(MITRE_TECHNIQUES),
        "ioc_extraction": {"precision": prec, "recall": rec, "tp": tp, "fp": fp, "fn": fn},
        "sample_mitre_mappings": sample_mappings,
    }
    with open(RESULTS_DIR / "day3_mitre_and_ioc.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
