"""
Day 3 Master Runner: Phishing Detection (English+UrduLish), MITRE ATT&CK RAG & IOCs, Alert Correlation -> 3 Incidents.
"""

import json
from week14.src.config import RESULTS_DIR, DOCS_DIR
from week14.src.day3.phishing_detector import evaluate_phishing_and_urls
from week14.src.day3.mitre_intel import evaluate_mitre_and_ioc
from week14.src.day3.alert_correlation import simulate_3_multistage_attacks, correlate_alerts_into_incidents


def run_day3() -> dict:
    print("=" * 70)
    print("WEEK 14 DAY 3: PHISHING, MITRE ATT&CK RAG & ALERT CORRELATION")
    print("=" * 70)

    phish_res = evaluate_phishing_and_urls()
    print("[1/3] Phishing Email Detection Models:")
    for m in phish_res["email_models"]:
        print(f"  - {m['model']:48s} | F1={m['f1']} | Acc={m['accuracy']}")
    print(f"  - URL Classifier: F1={phish_res['url_classifier']['f1']} | UrduLish Demo Verdict={phish_res['urdulish_explanation_demo']['verdict']}")

    mitre_res = evaluate_mitre_and_ioc()
    print(f"[2/3] MITRE ATT&CK RAG ({mitre_res['mitre_techniques_indexed']} techniques) & IOC Extraction: Precision={mitre_res['ioc_extraction']['precision']} | Recall={mitre_res['ioc_extraction']['recall']}.")

    alerts = simulate_3_multistage_attacks()
    corr_res = correlate_alerts_into_incidents(alerts)
    print(f"[3/3] Alert Correlation: {corr_res['compression_ratio']} | 3 Scenarios -> 3 Incidents={corr_res['each_scenario_is_1_incident']}.")

    _write_day3_report(phish_res, mitre_res, corr_res)
    out = {"phishing": phish_res, "mitre": mitre_res, "correlation": corr_res}
    with open(RESULTS_DIR / "day3_summary.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return out


def _write_day3_report(phish_res, mitre_res, corr_res):
    lines = [
        "# Week 14 Day 3: Phishing Detection, MITRE Mapping & Alert Correlation Report",
        "",
        "## 1. Phishing Email & URL Classifier Comparison (Including UrduLish)",
        "",
        "| Model | Accuracy | Precision | Recall | F1 |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for m in phish_res["email_models"]:
        lines.append(f"| **{m['model']}** | `{m['accuracy']}` | `{m['precision']}` | `{m['recall']}` | `{m['f1']}` |")
    u = phish_res["url_classifier"]
    lines.append(f"| **{u['model']}** | `{u['accuracy']}` | `{u['precision']}` | `{u['recall']}` | `{u['f1']}` |")

    lines.extend([
        "",
        "## 2. Threat Intel IOC Extraction & MITRE ATT&CK Mapping",
        f"- **IOC Precision**: `{mitre_res['ioc_extraction']['precision']}` | **Recall**: `{mitre_res['ioc_extraction']['recall']}`",
        "",
        "## 3. Graph Alert Correlation (Alerts -> Incidents)",
        f"- **Compression**: `{corr_res['compression_ratio']}`",
        f"- **3 Multi-Stage Attacks Each Collapsed to 1 Incident**: `{corr_res['each_scenario_is_1_incident']}`",
        "",
        "| Incident ID | Title | Priority | Severity | Kill Chain Progression |",
        "| :--- | :--- | :---: | :---: | :--- |",
    ])
    for inc in corr_res["incidents"]:
        lines.append(f"| `{inc['incident_id']}` | {inc['title']} | `{inc['priority_score']}` | **{inc['severity']}** | {' -> '.join(inc['kill_chain_progression'])} |")

    with open(DOCS_DIR / "day3_phishing_mitre_correlation_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run_day3()
