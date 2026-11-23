"""
Pydantic Data Schemas for Legal Structure Extraction.
Standardizes Statutes, Judgments, and Contracts for Khan & Associates.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class SectionSchema(BaseModel):
    section_number: str
    title: str
    text: str
    punishment_or_remedy: Optional[str] = None
    sub_sections: List[str] = Field(default_factory=list)


class StatuteSchema(BaseModel):
    doc_id: str
    act_name: str
    act_number: str
    year: int
    jurisdiction: str
    preamble: str
    sections: List[SectionSchema]
    total_sections: int = 0
    source: Optional[str] = None
    matter_id: Optional[str] = None


class PartiesSchema(BaseModel):
    petitioner: str
    respondent: str


class AdvocatesSchema(BaseModel):
    for_petitioner: Optional[str] = None
    for_respondent: Optional[str] = None


class JudgmentSchema(BaseModel):
    doc_id: str
    court: str
    bench: str
    case_number: str
    citation: str
    judgment_date: str
    parties: PartiesSchema
    advocates: AdvocatesSchema
    subject: str
    statutes_cited: List[str] = Field(default_factory=list)
    headnotes: str
    facts: str
    issues: List[str]
    reasoning: str
    holding: str
    disposition: str
    matter_id: str


class ClauseSchema(BaseModel):
    clause_number: str
    title: str
    text: str
    clause_type: Optional[str] = None


class ContractSchema(BaseModel):
    doc_id: str
    title: str
    contract_type: str
    parties: Dict[str, str]
    effective_date: str
    governing_law: str
    clauses: List[ClauseSchema]
    total_clauses: int = 0
    matter_id: str
