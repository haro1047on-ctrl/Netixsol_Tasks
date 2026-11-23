"""
Vector Database Storage Module using ChromaDB.
Stores legal chunks with rich metadata (Act, section, court, year, page, matter ID)
and provides semantic vector search.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings

from week12.src.config import CHROMA_DB_DIR, DEFAULT_EMBEDDING_MODEL


class LegalVectorStore:
    """
    Manages persistent ChromaDB vector collections for Khan & Associates legal knowledge base.
    """

    def __init__(self, persist_dir: Optional[Path] = None, collection_name: str = "khan_associates_legal"):
        self.persist_dir = persist_dir or CHROMA_DB_DIR
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(path=str(self.persist_dir))
        
        # Initialize or get collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Khan & Associates Legal Corpus Embeddings (ChromaDB)"}
        )

    def add_chunks(self, chunks: List[Dict[str, Any]], batch_size: int = 100):
        """
        Adds legal chunks into ChromaDB with metadata.
        """
        if not chunks:
            return 0

        total_added = 0
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            ids = []
            documents = []
            metadatas = []

            for item in batch:
                cid = item["chunk_id"]
                text = item["text"]
                raw_meta = item.get("metadata", {})

                # Chroma metadata values must be str, int, float, or bool
                clean_meta = {}
                for k, v in raw_meta.items():
                    if isinstance(v, (str, int, float, bool)):
                        clean_meta[k] = v
                    elif v is None:
                        clean_meta[k] = ""
                    else:
                        clean_meta[k] = str(v)

                # Ensure required legal fields exist
                clean_meta.setdefault("act", "")
                clean_meta.setdefault("section", "")
                clean_meta.setdefault("court", "")
                clean_meta.setdefault("year", 0)
                clean_meta.setdefault("page", 1)
                clean_meta.setdefault("matter_id", "")
                clean_meta.setdefault("doc_type", "")

                ids.append(cid)
                documents.append(text)
                metadatas.append(clean_meta)

            self.collection.upsert(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
            total_added += len(batch)

        return total_added

    def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Executes semantic vector search with optional legal metadata filters.
        """
        kwargs = {
            "query_texts": [query],
            "n_results": n_results
        }
        if filter_metadata:
            kwargs["where"] = filter_metadata

        results = self.collection.query(**kwargs)
        formatted_results = []

        if results and results.get("ids") and len(results["ids"]) > 0:
            doc_ids = results["ids"][0]
            docs = results["documents"][0] if results.get("documents") else []
            metas = results["metadatas"][0] if results.get("metadatas") else []
            distances = results["distances"][0] if results.get("distances") else []

            for rank, (cid, doc, meta) in enumerate(zip(doc_ids, docs, metas), 1):
                dist = distances[rank - 1] if rank - 1 < len(distances) else None
                score = round(1.0 - (dist if dist is not None else 0.5), 4)
                formatted_results.append({
                    "rank": rank,
                    "chunk_id": cid,
                    "score": score,
                    "text": doc,
                    "metadata": meta
                })

        return formatted_results

    def count(self) -> int:
        return self.collection.count()
