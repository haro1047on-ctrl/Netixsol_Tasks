"""
Section-Level Legal Chunker.
Chunks documents according to structural legal boundaries:
- Statutes: Individual Section (Section 302, 497, etc.)
- Judgments: Distinct segments (Headnotes, Facts, Issues, Analysis/Reasoning, Holding)
- Contracts: Individual Clause (Clause 1.0, 2.0, etc.)
"""

from typing import List, Dict, Any


class SectionLevelChunker:
    """
    Splits legal documents on semantically meaningful unit boundaries.
    """

    def __init__(self):
        self.strategy_name = "section_level"

    def chunk_statute(self, statute_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        chunks = []
        doc_id = statute_data.get("doc_id") or statute_data.get("id", "STAT")
        act_name = statute_data.get("act_name", "")
        year = statute_data.get("year", 0)

        # Optional Preamble chunk
        preamble = statute_data.get("preamble", "")
        if preamble:
            chunks.append({
                "chunk_id": f"{doc_id}_sec_preamble",
                "text": f"Preamble to {act_name} ({year}):\n{preamble}",
                "metadata": {
                    "doc_id": doc_id,
                    "act": act_name,
                    "section": "Preamble",
                    "year": year,
                    "strategy": self.strategy_name,
                    "doc_type": "statute"
                }
            })

        for sec in statute_data.get("sections", []):
            sec_num = sec.get("section_number", "")
            sec_title = sec.get("title", "")
            sec_text = sec.get("text", "")
            punishment = sec.get("punishment_or_remedy") or sec.get("punishment", "")

            full_chunk_text = f"{act_name} - Section {sec_num}. {sec_title}\n{sec_text}"
            if punishment:
                full_chunk_text += f"\nConsequence/Punishment: {punishment}"

            chunks.append({
                "chunk_id": f"{doc_id}_sec_{sec_num}",
                "text": full_chunk_text,
                "metadata": {
                    "doc_id": doc_id,
                    "act": act_name,
                    "section": f"Section {sec_num}",
                    "section_title": sec_title,
                    "year": year,
                    "strategy": self.strategy_name,
                    "doc_type": "statute"
                }
            })

        return chunks

    def chunk_judgment(self, judgment_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        chunks = []
        doc_id = judgment_data.get("doc_id") or judgment_data.get("id", "JUD")
        citation = judgment_data.get("citation", "")
        court = judgment_data.get("court", "")
        year = judgment_data.get("judgment_date", "")[:4] if judgment_data.get("judgment_date") else "2024"
        parties = judgment_data.get("parties", {})
        petitioner = parties.get("petitioner", "") if isinstance(parties, dict) else ""
        respondent = parties.get("respondent", "") if isinstance(parties, dict) else ""
        matter_id = judgment_data.get("matter_id", f"KNA-JUD-{doc_id}")

        sections_to_chunk = [
            ("Headnotes", judgment_data.get("headnotes", "")),
            ("Facts", judgment_data.get("facts", "")),
            ("Issues", "Points for Determination:\n" + "\n".join(judgment_data.get("issues", [])) if isinstance(judgment_data.get("issues"), list) else str(judgment_data.get("issues"))),
            ("Reasoning", judgment_data.get("reasoning", "")),
            ("Holding", f"Final Holding: {judgment_data.get('holding', '')}\nDisposition: {judgment_data.get('disposition', '')}")
        ]

        for s_idx, (sec_name, sec_content) in enumerate(sections_to_chunk):
            if not sec_content or not sec_content.strip():
                continue

            chunk_text = f"[{court} | {citation}]\nParties: {petitioner} v. {respondent}\nSection: {sec_name}\n\n{sec_content}"
            chunks.append({
                "chunk_id": f"{doc_id}_sec_{sec_name.lower()}",
                "text": chunk_text,
                "metadata": {
                    "doc_id": doc_id,
                    "citation": citation,
                    "court": court,
                    "year": int(year) if year.isdigit() else 2024,
                    "section": sec_name,
                    "matter_id": matter_id,
                    "strategy": self.strategy_name,
                    "doc_type": "judgment"
                }
            })

        return chunks

    def chunk_contract(self, contract_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        chunks = []
        doc_id = contract_data.get("doc_id") or contract_data.get("id", "CTR")
        title = contract_data.get("title", "")
        contract_type = contract_data.get("contract_type", "")
        gov_law = contract_data.get("governing_law", "")
        matter_id = contract_data.get("matter_id", f"KNA-CTR-{doc_id}")

        for c in contract_data.get("clauses", []):
            c_num = c.get("clause_number", "")
            c_title = c.get("title", "")
            c_text = c.get("text", "")
            c_type = c.get("clause_type", "General")

            chunk_text = f"Contract: {title} ({contract_type})\nGoverning Law: {gov_law}\nClause {c_num} - {c_title} [{c_type}]:\n{c_text}"
            chunks.append({
                "chunk_id": f"{doc_id}_clause_{c_num.replace(' ', '_').replace('.', '_')}",
                "text": chunk_text,
                "metadata": {
                    "doc_id": doc_id,
                    "title": title,
                    "contract_type": contract_type,
                    "section": f"Clause {c_num}",
                    "clause_type": c_type,
                    "governing_law": gov_law,
                    "matter_id": matter_id,
                    "strategy": self.strategy_name,
                    "doc_type": "contract"
                }
            })

        return chunks
