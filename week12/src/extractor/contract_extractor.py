"""
Contract Structure Extractor.
Decomposes commercial agreements into parties, effective dates, governing law, and individual structured clauses.
"""

import re
import json
from pathlib import Path
from typing import Dict, Any, List

from week12.src.extractor.schemas import ContractSchema, ClauseSchema


class ContractExtractor:
    """
    Extracts structured contract metadata and individual clauses into ContractSchema JSON.
    """

    def __init__(self):
        # Clause patterns: "Clause 1.0", "1. Title", "Section 1", "Article I"
        self.clause_pattern = re.compile(
            r"(?:Clause|Article|Section)?\s*(\d+(?:\.\d+)?|[IVXLCDM]+)\.?\s+([^\n\r\.\:]+)(?:[\.\:\-])\s*(.*?)(?=(?:(?:Clause|Article|Section)?\s*(?:\d+(?:\.\d+)?|[IVXLCDM]+)\.?\s+[^\n\r\.\:]+[\.\:\-])|\Z)",
            re.DOTALL | re.IGNORECASE
        )

    def extract_from_json(self, data: Dict[str, Any]) -> ContractSchema:
        """Parses contract from JSON structure."""
        clauses = []
        for c in data.get("clauses", []):
            clauses.append(ClauseSchema(
                clause_number=str(c.get("clause_number", "")),
                title=c.get("title", ""),
                text=c.get("text", ""),
                clause_type=self._classify_clause_type(c.get("title", ""))
            ))

        return ContractSchema(
            doc_id=data.get("id") or data.get("doc_id", "CTR_000"),
            title=data.get("title", "Commercial Agreement"),
            contract_type=data.get("contract_type", "General Commercial"),
            parties=data.get("parties", {"party_a": "First Party", "party_b": "Second Party"}),
            effective_date=data.get("effective_date", "2024-01-01"),
            governing_law=data.get("governing_law", "Pakistan"),
            clauses=clauses,
            total_clauses=len(clauses),
            matter_id=data.get("matter_id", f"KNA-CTR-{data.get('id', '000')}")
        )

    def extract_from_text(self, text: str, doc_id: str = "CTR_RAW") -> ContractSchema:
        """Parses raw text of an agreement into structured ContractSchema."""
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        title = lines[0] if lines else "Commercial Agreement"

        # Extract parties
        parties = {"party_a": "First Party", "party_b": "Second Party"}
        m_parties = re.search(r"BETWEEN\s+(.*?)\s+AND\s+(.*?)(?=\.|\n)", text, re.IGNORECASE)
        if m_parties:
            parties["party_a"] = m_parties.group(1).strip()
            parties["party_b"] = m_parties.group(2).strip()

        # Governing law
        gov_law = "Pakistan"
        m_law = re.search(r"governed by.*?laws of\s+([^\.\n]+)", text, re.IGNORECASE)
        if m_law:
            gov_law = m_law.group(1).strip()

        # Clauses
        matches = list(self.clause_pattern.finditer(text))
        clauses = []
        for m in matches:
            c_num = m.group(1).strip()
            c_title = m.group(2).strip()
            c_text = m.group(3).strip()
            clauses.append(ClauseSchema(
                clause_number=c_num,
                title=c_title,
                text=c_text,
                clause_type=self._classify_clause_type(c_title)
            ))

        return ContractSchema(
            doc_id=doc_id,
            title=title,
            contract_type="Commercial Contract",
            parties=parties,
            effective_date="2024-01-01",
            governing_law=gov_law,
            clauses=clauses,
            total_clauses=len(clauses),
            matter_id=f"KNA-CTR-{doc_id}"
        )

    def _classify_clause_type(self, title: str) -> str:
        t = title.lower()
        if "confidential" in t or "nda" in t:
            return "Confidentiality"
        elif "indemn" in t:
            return "Indemnification"
        elif "terminat" in t:
            return "Termination"
        elif "dispute" in t or "arbitrat" in t:
            return "Dispute Resolution"
        elif "govern" in t or "law" in t or "jurisdiction" in t:
            return "Governing Law"
        elif "payment" in t or "fee" in t or "price" in t or "rent" in t:
            return "Payment & Commercial Terms"
        elif "liabilit" in t or "damage" in t:
            return "Limitation of Liability"
        elif "warrant" in t:
            return "Warranties & Representations"
        elif "force majeure" in t:
            return "Force Majeure"
        elif "intellectual" in t or "ip" in t:
            return "Intellectual Property"
        else:
            return "General Covenant"

    def process_file_and_save(self, input_path: Path, output_path: Path) -> Dict[str, Any]:
        if input_path.suffix.lower() == ".json":
            with open(input_path, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
            schema = self.extract_from_json(raw_data)
        else:
            with open(input_path, "r", encoding="utf-8") as f:
                content = f.read()
            schema = self.extract_from_text(content, doc_id=input_path.stem)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        res_dict = schema.model_dump()
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(res_dict, f, indent=2, ensure_ascii=False)

        return res_dict
