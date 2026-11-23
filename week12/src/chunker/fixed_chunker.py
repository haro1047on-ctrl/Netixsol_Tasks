"""
Fixed-Size Legal Chunker.
Applies sliding window chunking with fixed character length and overlap.
"""

from typing import List, Dict, Any


class FixedSizeChunker:
    """
    Splits text into uniform windows of size `chunk_size` with `overlap`.
    Notice: Ignores legal semantic boundaries (sections, clauses).
    """

    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.strategy_name = "fixed_size"

    def chunk_document(self, doc_id: str, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not text:
            return []

        chunks = []
        step = max(1, self.chunk_size - self.overlap)
        total_len = len(text)
        chunk_idx = 0

        for start in range(0, total_len, step):
            end = min(total_len, start + self.chunk_size)
            chunk_text = text[start:end].strip()
            if not chunk_text:
                continue

            chunk_meta = dict(metadata)
            chunk_meta.update({
                "chunk_id": f"{doc_id}_fix_{chunk_idx:04d}",
                "chunk_index": chunk_idx,
                "strategy": self.strategy_name,
                "start_char": start,
                "end_char": end,
                "char_length": len(chunk_text)
            })

            chunks.append({
                "chunk_id": chunk_meta["chunk_id"],
                "text": chunk_text,
                "metadata": chunk_meta
            })
            chunk_idx += 1

            if end >= total_len:
                break

        return chunks
