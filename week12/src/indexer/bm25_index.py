"""
BM25 Inverted Index Module.
Tokenizes legal texts, statutes, and citations and builds an exact-keyword BM25 index.
"""

import pickle
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from rank_bm25 import BM25Okapi

from week12.src.config import BM25_INDEX_DIR


class LegalBM25Index:
    """
    BM25Okapi index with legal tokenization for statutes, citations, sections, and Latin maxims.
    """

    def __init__(self, index_dir: Optional[Path] = None):
        self.index_dir = index_dir or BM25_INDEX_DIR
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.bm25: Optional[BM25Okapi] = None
        self.chunks_lookup: List[Dict[str, Any]] = []
        self.corpus_size = 0

    @staticmethod
    def tokenize(text: str) -> List[str]:
        """
        Tokenizes text preserving legal keywords, section numbers (e.g. 302, 497, 489-f),
        case citations (SCMR, PLD, CLD), and Urdu/English words.
        """
        text_clean = text.lower()
        # Extract alphanumeric tokens and hyphenated terms like 489-f or 10-a
        tokens = re.findall(r"\b[a-z0-9]+(?:[\-][a-z0-9]+)*\b|[\u0600-\u06FF]+", text_clean)
        # Filter basic stopwords
        stopwords = {"the", "and", "is", "in", "to", "of", "a", "an", "that", "it", "with", "as", "for", "on", "was", "by", "at", "be"}
        return [t for t in tokens if t not in stopwords]

    def build_index(self, chunks: List[Dict[str, Any]]):
        """
        Builds BM25 index from a list of structured chunk dicts.
        """
        self.chunks_lookup = chunks
        self.corpus_size = len(chunks)

        tokenized_corpus = [self.tokenize(c["text"]) for c in chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)
        return self.corpus_size

    def search(self, query: str, top_k: int = 5, filter_dict: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Queries BM25 index and returns top-k matching chunks with scores.
        """
        if self.bm25 is None or not self.chunks_lookup:
            return []

        tokenized_query = self.tokenize(query)
        if not tokenized_query:
            return []

        doc_scores = self.bm25.get_scores(tokenized_query)
        # Pair with chunk index
        scored_pairs = list(enumerate(doc_scores))
        scored_pairs.sort(key=lambda x: x[1], reverse=True)

        results = []
        for idx, score in scored_pairs:
            if score <= 0.0:
                continue
            chunk = self.chunks_lookup[idx]
            meta = chunk.get("metadata", {})

            # Apply filtering if requested
            if filter_dict:
                match = True
                for fk, fv in filter_dict.items():
                    if meta.get(fk) != fv:
                        match = False
                        break
                if not match:
                    continue

            results.append({
                "rank": len(results) + 1,
                "chunk_id": chunk["chunk_id"],
                "score": round(float(score), 4),
                "text": chunk["text"],
                "metadata": meta
            })

            if len(results) >= top_k:
                break

        return results

    def save(self, file_name: str = "legal_bm25_index.pkl"):
        """Saves BM25 index and chunk metadata to disk."""
        save_path = self.index_dir / file_name
        with open(save_path, "wb") as f:
            pickle.dump({
                "bm25": self.bm25,
                "chunks": self.chunks_lookup,
                "corpus_size": self.corpus_size
            }, f)
        return save_path

    def load(self, file_name: str = "legal_bm25_index.pkl"):
        """Loads BM25 index from disk."""
        load_path = self.index_dir / file_name
        if not load_path.exists():
            raise FileNotFoundError(f"BM25 index not found: {load_path}")
        with open(load_path, "rb") as f:
            data = pickle.load(f)
            self.bm25 = data["bm25"]
            self.chunks_lookup = data["chunks"]
            self.corpus_size = data["corpus_size"]
        return self.corpus_size
