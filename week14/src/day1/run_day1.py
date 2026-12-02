"""
Day 1 Master Runner: Streaming -> Drain3+Regex Parsing -> ECS + DuckDB Storage -> Security EDA.
"""

import json
from week14.src.config import RESULTS_DIR
from week14.src.day1.streaming_pipeline import generate_security_stream_events, run_streaming_throughput_test
from week14.src.day1.log_parser import evaluate_log_parsing
from week14.src.day1.ecs_normalizer import normalize_to_ecs, store_in_siem_duckdb
from week14.src.day1.security_eda import run_security_eda


def run_day1() -> dict:
    print("=" * 70)
    print("WEEK 14 DAY 1: PAYRAH SECURITY STREAMING, PARSING, ECS & EDA")
    print("=" * 70)

    events = generate_security_stream_events(n_events=8000)
    stream_res = run_streaming_throughput_test(events)
    print(f"[1/4] Streaming Replay: {stream_res['events_replayed']} events @ {stream_res['throughput_events_per_sec']} events/sec.")

    parse_res = evaluate_log_parsing(events)
    print(f"[2/4] Drain3 + Regex Parsing: Grouping Accuracy={parse_res['template_grouping_accuracy_pct']}% | Regex Coverage={parse_res['regex_field_extraction_coverage_pct']}%.")

    ecs_records = normalize_to_ecs(events)
    siem_res = store_in_siem_duckdb(ecs_records)
    print(f"[3/4] ECS Normalization & DuckDB SIEM: Stored {siem_res['rows_stored']} enriched events.")

    eda_res = run_security_eda()
    print(f"[4/4] Security EDA & Notebook complete. Attack imbalance={eda_res['attack_rate_pct']}%.")

    out = {"streaming": stream_res, "parsing": parse_res, "siem": siem_res, "eda": eda_res}
    with open(RESULTS_DIR / "day1_summary.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return out


if __name__ == "__main__":
    run_day1()
