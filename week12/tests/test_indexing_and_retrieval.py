"""
Tests for Vector Store (ChromaDB), BM25 Index, and Hybrid Retriever.
"""

from pathlib import Path
import pytest

from week12.src.config import CHROMA_DB_DIR, BM25_INDEX_DIR
from week12.src.indexer.vector_store import LegalVectorStore
from week12.src.indexer.bm25_index import LegalBM25Index
from week12.src.indexer.hybrid_retriever import HybridLegalRetriever


def test_bm25_exact_citation_search():
    bm25 = LegalBM25Index()
    test_chunks = [
        {
            "chunk_id": "CHUNK_PPC_302",
            "text": "Pakistan Penal Code Section 302 Qatl-i-Amd murder punishment death or imprisonment for life.",
            "metadata": {"act": "Pakistan Penal Code", "section": "Section 302", "year": 1860}
        },
        {
            "chunk_id": "CHUNK_CRPC_497",
            "text": "Code of Criminal Procedure Section 497 post-arrest bail in non-bailable offences further inquiry.",
            "metadata": {"act": "Code of Criminal Procedure", "section": "Section 497", "year": 1898}
        },
        {
            "chunk_id": "CHUNK_CTR_NDA",
            "text": "Mutual Non-Disclosure Agreement Clause 5 confidentiality obligations and proprietary data protection.",
            "metadata": {"title": "NDA", "section": "Clause 5", "year": 2024}
        }
    ]

    bm25.build_index(test_chunks)
    res = bm25.search("Section 302 murder", top_k=1)
    assert len(res) == 1
    assert res[0]["chunk_id"] == "CHUNK_PPC_302"

    res_bail = bm25.search("post-arrest bail 497", top_k=1)
    assert len(res_bail) == 1
    assert res_bail[0]["chunk_id"] == "CHUNK_CRPC_497"


def test_hybrid_retriever_fusion():
    vec_store = LegalVectorStore(collection_name="test_hybrid_col")
    bm25 = LegalBM25Index()

    test_chunks = [
        {
            "chunk_id": "CHUNK_PPC_302",
            "text": "Pakistan Penal Code Section 302 Qatl-i-Amd murder punishment death or life.",
            "metadata": {"act": "Pakistan Penal Code", "section": "Section 302", "year": 1860}
        },
        {
            "chunk_id": "CHUNK_CRPC_497",
            "text": "Code of Criminal Procedure Section 497 bail in non-bailable offences.",
            "metadata": {"act": "Code of Criminal Procedure", "section": "Section 497", "year": 1898}
        }
    ]

    vec_store.add_chunks(test_chunks)
    bm25.build_index(test_chunks)

    retriever = HybridLegalRetriever(vec_store, bm25)
    fused_results = retriever.retrieve("Section 302 murder punishment", top_k=2)

    assert len(fused_results) > 0
    assert fused_results[0]["chunk_id"] == "CHUNK_PPC_302"
    assert "hybrid_score" in fused_results[0]
