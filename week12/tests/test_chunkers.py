"""
Tests for Fixed, Section-Level, and Parent-Child Chunkers.
"""

import pytest
from week12.src.chunker.fixed_chunker import FixedSizeChunker
from week12.src.chunker.section_chunker import SectionLevelChunker
from week12.src.chunker.parent_child_chunker import ParentChildChunker


def test_fixed_size_chunker():
    chunker = FixedSizeChunker(chunk_size=100, overlap=20)
    text = "Section 302 of the Pakistan Penal Code provides that whoever commits murder shall be punished with death or imprisonment for life."
    chunks = chunker.chunk_document("TEST_001", text, {"act": "PPC"})

    assert len(chunks) >= 2
    for c in chunks:
        assert len(c["text"]) <= 100
        assert c["metadata"]["strategy"] == "fixed_size"


def test_section_level_chunker():
    chunker = SectionLevelChunker()
    statute_data = {
        "id": "STAT_TEST",
        "act_name": "Pakistan Penal Code",
        "year": 1860,
        "sections": [
            {"section_number": "302", "title": "Punishment for Murder", "text": "Whoever commits murder shall be punished with death."},
            {"section_number": "378", "title": "Theft", "text": "Whoever takes moveable property dishonestly commits theft."}
        ]
    }
    chunks = chunker.chunk_statute(statute_data)
    assert len(chunks) == 2
    assert "Section 302" in chunks[0]["text"]
    assert chunks[0]["metadata"]["section"] == "Section 302"


def test_parent_child_chunker():
    chunker = ParentChildChunker(target_child_size=60)
    parent_text = "This is the first sentence of the clause. This is the second sentence regarding dispute resolution. This is the third sentence regarding governing law."
    res = chunker.create_hierarchical_chunks(
        doc_id="CTR_TEST",
        parent_id="CTR_TEST_clause_1",
        parent_title="Dispute Clause",
        parent_text=parent_text,
        base_metadata={"title": "Contract"}
    )

    parent = res["parent"]
    children = res["children"]

    assert parent["chunk_id"] == "CTR_TEST_clause_1"
    assert len(children) >= 2
    for ch in children:
        assert ch["metadata"]["parent_id"] == parent["chunk_id"]
        assert ch["metadata"]["is_child"] is True
