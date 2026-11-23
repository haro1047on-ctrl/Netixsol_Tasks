"""
Hybrid Legal Retriever.
Combines Vector Similarity Search (dense semantic) and BM25 (sparse keyword/citation)
using Reciprocal Rank Fusion (RRF) to deliver optimal precision for Khan & Associates lawyers.
"""

from typing import List, Dict, Any, Optional

from week12.src.indexer.vector_store import LegalVectorStore
from week12.src.indexer.bm25_index import LegalBM25Index


class HybridLegalRetriever:
    """
    Unified retriever fusing ChromaDB vector search and BM25Okapi via Reciprocal Rank Fusion.
    """

    def __init__(self, vector_store: LegalVectorStore, bm25_index: LegalBM25Index, rrf_k: int = 60):
        self.vector_store = vector_store
        self.bm25_index = bm25_index
        self.rrf_k = rrf_k

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        vector_weight: float = 0.5,
        bm25_weight: float = 0.5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Executes hybrid retrieval:
        1. Dense retrieval via ChromaDB
        2. Sparse retrieval via BM25Okapi
        3. Fuses rankings using weighted Reciprocal Rank Fusion (RRF)
        """
        # 1. Fetch dense candidates (fetch 2x top_k for fusion)
        vec_results = self.vector_store.search(query, n_results=top_k * 2, filter_metadata=filter_metadata)

        # 2. Fetch sparse candidates
        bm25_results = self.bm25_index.search(query, top_k=top_k * 2, filter_dict=filter_metadata)

        # 3. Reciprocal Rank Fusion
        fused_scores = {}
        chunk_data_map = {}

        for rank, res in enumerate(vec_results, 1):
            cid = res["chunk_id"]
            chunk_data_map[cid] = res
            fused_scores[cid] = fused_scores.get(cid, 0.0) + (vector_weight * (1.0 / (self.rrf_k + rank)))

        for rank, res in enumerate(bm25_results, 1):
            cid = res["chunk_id"]
            if cid not in chunk_data_map:
                chunk_data_map[cid] = res
            fused_scores[cid] = fused_scores.get(cid, 0.0) + (bm25_weight * (1.0 / (self.rrf_k + rank)))

        # Sort by fused score
        sorted_candidates = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)

        final_results = []
        for rank, (cid, score) in enumerate(sorted_candidates[:top_k], 1):
            base_item = chunk_data_map[cid]
            final_results.append({
                "rank": rank,
                "chunk_id": cid,
                "hybrid_score": round(score, 5),
                "text": base_item["text"],
                "metadata": base_item["metadata"]
            })

        return final_results
