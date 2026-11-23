"""
Statute Structure Extractor (Act -> Sections).
Parses raw statutes and extracts Act metadata, preamble, and individual section structures into JSON.
"""

import re
import json
from pathlib import Path
from typing import Dict, Any, List

from week12.src.extractor.schemas import StatuteSchema, SectionSchema


class StatuteExtractor:
    """
    Converts raw statute documents into structured StatuteSchema JSON.
    """

    def __init__(self):
        # Section pattern: Section 302. Title or 302. Title
        self.section_pattern = re.compile(
            r"(?:Section\s+|Sec\.\s+)?(\d+[A-Za-z\-]*)\.\s+([^\n\r\.\:]+)(?:[\.\:\-])\s*(.*?)(?=(?:(?:Section\s+|Sec\.\s+)?\d+[A-Za-z\-]*\.\s+[^\n\r\.\:]+[\.\:\-])|\Z)",
            re.DOTALL | re.IGNORECASE
        )

    def extract_from_json(self, json_data: Dict[str, Any]) -> StatuteSchema:
        """Parses statute from JSON format."""
        sections = []
        for s in json_data.get("sections", []):
            sections.append(SectionSchema(
                section_number=str(s.get("section_number", "")),
                title=s.get("title", ""),
                text=s.get("text", ""),
                punishment_or_remedy=s.get("punishment") or s.get("punishment_or_remedy"),
                sub_sections=s.get("sub_sections", [])
            ))

        return StatuteSchema(
            doc_id=json_data.get("id") or json_data.get("doc_id", "STAT_000"),
            act_name=json_data.get("act_name", "Unknown Act"),
            act_number=json_data.get("act_number", ""),
            year=int(json_data.get("year", 0)),
            jurisdiction=json_data.get("jurisdiction", "Pakistan (Federal)"),
            preamble=json_data.get("preamble", ""),
            sections=sections,
            total_sections=len(sections),
            source=json_data.get("source"),
            matter_id=json_data.get("matter_id")
        )

    def extract_from_text(self, text: str, doc_id: str = "STAT_RAW") -> StatuteSchema:
        """Parses raw text of an Act into structured StatuteSchema."""
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        act_name = lines[0] if lines else "Unknown Act"
        act_number = ""
        year = 1900
        preamble = ""

        for idx, line in enumerate(lines[:6]):
            if "Act" in line or "Ordinance" in line:
                act_number = line
                match_yr = re.search(r"\b(18\d{2}|19\d{2}|20\d{2})\b", line)
                if match_yr:
                    year = int(match_yr.group(1))
            if "Whereas" in line or "preamble" in line.lower():
                preamble = line

        # Extract sections
        matches = list(self.section_pattern.finditer(text))
        sections = []
        for m in matches:
            sec_num = m.group(1).strip()
            sec_title = m.group(2).strip()
            sec_body = m.group(3).strip()
            sections.append(SectionSchema(
                section_number=sec_num,
                title=sec_title,
                text=sec_body
            ))

        return StatuteSchema(
            doc_id=doc_id,
            act_name=act_name,
            act_number=act_number,
            year=year,
            jurisdiction="Pakistan (Federal)",
            preamble=preamble,
            sections=sections,
            total_sections=len(sections)
        )

    def process_file_and_save(self, input_path: Path, output_path: Path) -> Dict[str, Any]:
        """Reads file, extracts structure, and saves to output JSON."""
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
