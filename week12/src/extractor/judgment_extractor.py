"""
Judgment Structure Extractor.
Extracts court, bench, case number, citation, parties, headnotes, facts, issues, reasoning, and holding into JSON.
"""

import re
import json
from pathlib import Path
from typing import Dict, Any, List

from week12.src.extractor.schemas import JudgmentSchema, PartiesSchema, AdvocatesSchema


class JudgmentExtractor:
    """
    Extracts structured Pakistani judgment details into JudgmentSchema JSON.
    """

    def __init__(self):
        self.citation_pattern = re.compile(r"(\d{4}\s+(?:SCMR|PLD|CLD|MLD|PCrLJ|YLR|PTD|PLC)\s+\d+)", re.IGNORECASE)
        self.case_no_pattern = re.compile(r"(?:Case\s*No\.?|Criminal Appeal No\.?|Civil Petition No\.?|Writ Petition No\.?)\s*[:\-]?\s*([^\n\r]+)", re.IGNORECASE)

    def extract_from_json(self, data: Dict[str, Any]) -> JudgmentSchema:
        """Parses judgment from pre-structured or raw JSON."""
        parties_data = data.get("parties", {})
        if isinstance(parties_data, dict):
            parties = PartiesSchema(
                petitioner=parties_data.get("petitioner", "Unknown Petitioner"),
                respondent=parties_data.get("respondent", "Unknown Respondent")
            )
        else:
            parties = PartiesSchema(petitioner="Petitioner", respondent="Respondent")

        adv_data = data.get("advocates", {})
        advocates = AdvocatesSchema(
            for_petitioner=adv_data.get("for_petitioner") if isinstance(adv_data, dict) else None,
            for_respondent=adv_data.get("for_respondent") if isinstance(adv_data, dict) else None
        )

        return JudgmentSchema(
            doc_id=data.get("id") or data.get("doc_id", "JUD_000"),
            court=data.get("court", "Superior Court of Pakistan"),
            bench=data.get("bench", "Single Bench"),
            case_number=data.get("case_number", "N/A"),
            citation=data.get("citation", "Unreported"),
            judgment_date=data.get("date_of_judgment") or data.get("judgment_date", "2024-01-01"),
            parties=parties,
            advocates=advocates,
            subject=data.get("subject", "General Legal Proceedings"),
            statutes_cited=data.get("statutes_cited", []),
            headnotes=data.get("headnotes", ""),
            facts=data.get("facts", ""),
            issues=data.get("issues", []) if isinstance(data.get("issues"), list) else [str(data.get("issues"))],
            reasoning=data.get("reasoning", ""),
            holding=data.get("holding", ""),
            disposition=data.get("disposition", "Order accordingly."),
            matter_id=data.get("matter_id", f"KNA-JUD-{data.get('id', '000')}")
        )

    def extract_from_text(self, text: str, doc_id: str = "JUD_RAW") -> JudgmentSchema:
        """Extracts judgment structure from plain text with legal regex parsers."""
        citation_m = self.citation_pattern.search(text)
        citation = citation_m.group(1) if citation_m else "Unreported"

        court = "Superior Court of Pakistan"
        first_lines = text[:500]
        if "SUPREME COURT" in first_lines.upper():
            court = "Supreme Court of Pakistan"
        elif "LAHORE HIGH COURT" in first_lines.upper():
            court = "Lahore High Court"
        elif "SINDH HIGH COURT" in first_lines.upper():
            court = "Sindh High Court"
        elif "ISLAMABAD HIGH COURT" in first_lines.upper():
            court = "Islamabad High Court"
        elif "PESHAWAR HIGH COURT" in first_lines.upper():
            court = "Peshawar High Court"

        # Bench
        bench = "Bench"
        bench_m = re.search(r"Bench:\s*([^\n\r]+)", text)
        if bench_m:
            bench = bench_m.group(1).strip()

        # Case No
        case_no_m = self.case_no_pattern.search(text)
        case_no = case_no_m.group(1).strip() if case_no_m else "N/A"

        # Parties
        petitioner = "Petitioner"
        respondent = "Respondent"
        parties_m = re.search(r"BETWEEN:\s*\n?(.*?)\.\.\.\s*Petitioner\s*\n?VERSUS\s*\n?(.*?)\.\.\.\s*Respondent", text, re.IGNORECASE | re.DOTALL)
        if parties_m:
            petitioner = parties_m.group(1).strip()
            respondent = parties_m.group(2).strip()

        # Sections
        facts = self._extract_section(text, r"1\.\s*FACTS:\s*(.*?)(?=2\.\s*POINTS|\Z)")
        issues_text = self._extract_section(text, r"2\.\s*POINTS FOR DETERMINATION:\s*(.*?)(?=3\.\s*ANALYSIS|\Z)")
        reasoning = self._extract_section(text, r"3\.\s*ANALYSIS & FINDINGS:\s*(.*?)(?=4\.\s*FINAL ORDER|\Z)")
        holding = self._extract_section(text, r"4\.\s*FINAL ORDER / HOLDING:\s*(.*?)(?=\Z)")

        return JudgmentSchema(
            doc_id=doc_id,
            court=court,
            bench=bench,
            case_number=case_no,
            citation=citation,
            judgment_date="2024-01-01",
            parties=PartiesSchema(petitioner=petitioner, respondent=respondent),
            advocates=AdvocatesSchema(for_petitioner=None, for_respondent=None),
            subject="Judicial Determination",
            statutes_cited=[],
            headnotes="",
            facts=facts or text[:300],
            issues=[issues_text] if issues_text else ["Determination of legal rights under the law."],
            reasoning=reasoning or text[300:800],
            holding=holding or "Relief granted as prayed.",
            disposition="Order accordingly.",
            matter_id=f"KNA-JUD-{doc_id}"
        )

    def _extract_section(self, text: str, pattern: str) -> str:
        m = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        return m.group(1).strip() if m else ""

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
