"""
Day 1 — Task 3: Log Parsing using Drain3 + Domain Regex Parsers.
Extracts structured templates and measures Template Parsing Accuracy on system/auth logs.
"""

import json
import re
from typing import Dict, Any, List
from drain3 import TemplateMiner
from drain3.template_miner_config import TemplateMinerConfig

from week14.src.config import RESULTS_DIR


class HybridLogParser:
    """
    Combines Drain3 unsupervised log clustering with deterministic regex field extractors
    for SSH, sudo, nginx API gateway, PostgreSQL, and systemd logs.
    """

    REGEX_PATTERNS = {
        "ssh_failed": re.compile(r"sshd\[\d+\]: Failed password for (?:invalid user )?(?P<user>\S+) from (?P<src_ip>\S+) port (?P<port>\d+)"),
        "ssh_accepted": re.compile(r"sshd\[\d+\]: Accepted \S+ for (?P<user>\S+) from (?P<src_ip>\S+) port (?P<port>\d+)"),
        "sudo_exec": re.compile(r"sudo:\s*(?P<user>\S+)\s*:.*USER=(?P<target_user>\S+)\s*;\s*COMMAND=(?P<command>.+)"),
        "postgres_denied": re.compile(r"postgres\[\d+\]: ERROR: permission denied for table (?P<table>\S+) by user (?P<user>\S+) from (?P<src_ip>\S+)"),
        "nginx_api": re.compile(r"nginx-api\[\d+\]: (?P<status>\d+) \S+ (?P<method>\S+) (?P<path>\S+) user=(?P<user>\S+) latency_ms=(?P<latency>\d+)"),
    }

    def __init__(self):
        cfg = TemplateMinerConfig()
        cfg.drain_sim_th = 0.45
        cfg.drain_depth = 4
        cfg.profiling_enabled = False
        self.miner = TemplateMiner(config=cfg)

    def parse_line(self, raw_log: str) -> Dict[str, Any]:
        # 1. Drain3 template extraction
        res = self.miner.add_log_message(raw_log)
        template_id = res["cluster_id"]
        template_str = res["template_mined"]

        # 2. Regex structured entity extraction
        matched_rule = "drain3_generic"
        extracted_fields: Dict[str, Any] = {}
        for rname, pat in self.REGEX_PATTERNS.items():
            m = pat.search(raw_log)
            if m:
                matched_rule = rname
                extracted_fields = m.groupdict()
                break

        return {
            "template_id": f"TPL_{template_id:03d}",
            "drain3_template": template_str,
            "regex_rule": matched_rule,
            "extracted_fields": extracted_fields,
        }


def evaluate_log_parsing(events: List[Dict[str, Any]]) -> Dict[str, Any]:
    parser = HybridLogParser()
    syslogs = [e for e in events if e["topic"] == "payrah.syslogs"]

    # Map ground-truth template -> cluster IDs to evaluate Grouping Accuracy (GA)
    gt_to_clusters: Dict[str, List[str]] = {}
    regex_matched = 0

    for ev in syslogs:
        parsed = parser.parse_line(ev["raw_log"])
        ev["template_id"] = parsed["template_id"]
        ev["drain3_template"] = parsed["drain3_template"]
        ev["regex_rule"] = parsed["regex_rule"]

        gt = ev["ground_truth_template"]
        gt_to_clusters.setdefault(gt, []).append(parsed["template_id"])
        if parsed["regex_rule"] != "drain3_generic":
            regex_matched += 1

    # Grouping accuracy: fraction of logs mapped to the dominant cluster of their ground-truth template
    correct_grouped = 0
    for gt, cids in gt_to_clusters.items():
        if not cids:
            continue
        most_common_cnt = max(cids.count(c) for c in set(cids))
        correct_grouped += most_common_cnt

    total = max(1, len(syslogs))
    parsing_accuracy = round(correct_grouped / total * 100, 2)
    regex_cov = round(regex_matched / total * 100, 2)

    report = {
        "total_syslogs_parsed": len(syslogs),
        "unique_ground_truth_templates": len(gt_to_clusters),
        "drain3_clusters_discovered": len(parser.miner.drain.clusters),
        "template_grouping_accuracy_pct": parsing_accuracy,
        "regex_field_extraction_coverage_pct": regex_cov,
        "sample_templates": [
            {"cluster_id": c.cluster_id, "size": c.size, "template": c.get_template()}
            for c in list(parser.miner.drain.clusters)[:8]
        ],
    }
    with open(RESULTS_DIR / "day1_parsing_accuracy.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report
