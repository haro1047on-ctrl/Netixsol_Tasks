"""
Tests for Corpus Inventory and Cataloging.
"""

import json
import csv
from pathlib import Path
import pytest

from week12.src.config import CORPUS_DIR


def test_inventory_files_exist():
    json_path = CORPUS_DIR / "inventory.json"
    csv_path = CORPUS_DIR / "inventory.csv"
    assert json_path.exists(), "inventory.json must exist"
    assert csv_path.exists(), "inventory.csv must exist"


def test_inventory_counts_and_types():
    json_path = CORPUS_DIR / "inventory.json"
    with open(json_path, "r", encoding="utf-8") as f:
        inventory = json.load(f)

    assert len(inventory) >= 290, f"Expected at least 290 items, found {len(inventory)}"

    type_counts = {}
    for item in inventory:
        t = item["type"]
        type_counts[t] = type_counts.get(t, 0) + 1

    assert type_counts.get("statute", 0) >= 10, f"Expected >= 10 statutes, found {type_counts.get('statute')}"
    assert type_counts.get("judgment", 0) >= 200, f"Expected >= 200 judgments, found {type_counts.get('judgment')}"
    assert type_counts.get("contract", 0) >= 50, f"Expected >= 50 contracts, found {type_counts.get('contract')}"
    assert type_counts.get("scanned_urdu", 0) >= 30, f"Expected >= 30 scanned/Urdu docs, found {type_counts.get('scanned_urdu')}"


def test_inventory_schema_fields():
    json_path = CORPUS_DIR / "inventory.json"
    with open(json_path, "r", encoding="utf-8") as f:
        inventory = json.load(f)

    required_fields = ["doc_id", "title", "type", "language", "pages", "source", "file_path", "matter_id"]
    for item in inventory[:50]:
        for field in required_fields:
            assert field in item, f"Missing {field} in inventory item {item.get('doc_id')}"
