"""
Parent-Child Legal Chunker (Hierarchical).
Creates Macro-level Parent chunks (full section/clause) and Micro-level Child chunks (sentences/sub-paragraphs).
During retrieval, Child chunks offer high-precision semantic matching, which map back to the parent for comprehensive context.
"""

import re
from typing import List, Dict, Any


class ParentChildChunker:
    """
    Hierarchical chunker that associates fine-grained child chunks with contextual parents.
    """

    def __init__(self, target_child_size: int = 250):
        self.target_child_size = target_child_size
        self.strategy_name = "parent_child"

    def create_hierarchical_chunks(
        self,
        doc_id: str,
        parent_id: str,
        parent_title: str,
        parent_text: str,
        base_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Takes a macro legal block (parent) and generates linked child chunks.
        """
        # Split parent text into sentences / sub-clauses
        sentences = re.split(r"(?<=[;\.\:\!\?])\s+", parent_text.strip())
        child_chunks = []
        current_child = []
        current_child_len = 0
        child_idx = 0

        for s in sentences:
            if not s.strip():
                continue
            current_child.append(s.strip())
            current_child_len += len(s)

            if current_child_len >= self.target_child_size:
                child_text = " ".join(current_child)
                child_id = f"{parent_id}_child_{child_idx:02d}"
                child_meta = dict(base_metadata)
                child_meta.update({
                    "chunk_id": child_id,
                    "parent_id": parent_id,
                    "parent_title": parent_title,
                    "is_child": True,
                    "strategy": self.strategy_name,
                    "child_index": child_idx
                })
                child_chunks.append({
                    "chunk_id": child_id,
                    "text": child_text,
                    "metadata": child_meta
                })
                current_child = []
                current_child_len = 0
                child_idx += 1

        if current_child:
            child_text = " ".join(current_child)
            child_id = f"{parent_id}_child_{child_idx:02d}"
            child_meta = dict(base_metadata)
            child_meta.update({
                "chunk_id": child_id,
                "parent_id": parent_id,
                "parent_title": parent_title,
                "is_child": True,
                "strategy": self.strategy_name,
                "child_index": child_idx
            })
            child_chunks.append({
                "chunk_id": child_id,
                "text": child_text,
                "metadata": child_meta
            })

        parent_meta = dict(base_metadata)
        parent_meta.update({
            "chunk_id": parent_id,
            "is_parent": True,
            "children_count": len(child_chunks),
            "strategy": self.strategy_name
        })

        parent_chunk = {
            "chunk_id": parent_id,
            "title": parent_title,
            "text": parent_text,
            "metadata": parent_meta
        }

        return {
            "parent": parent_chunk,
            "children": child_chunks
        }
