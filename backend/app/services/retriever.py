import os
import json
import faiss
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Tuple
from .embeddings import EmbeddingEngine

INDEX_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "indexes"

class VectorRetriever:
    def __init__(self, embedding_engine: EmbeddingEngine):
        self.embedding_engine = embedding_engine
        INDEX_DIR.mkdir(parents=True, exist_ok=True)

    def _get_index_paths(self, chunk_size: int) -> Tuple[Path, Path]:
        index_path = INDEX_DIR / f"faiss_index_{chunk_size}.bin"
        meta_path = INDEX_DIR / f"faiss_metadata_{chunk_size}.json"
        return index_path, meta_path

    def build_and_save_index(self, chunk_size: int, chunks: List[Dict[str, Any]]) -> int:
        """
        Embeds all chunks for a given chunk_size, constructs a FAISS IndexFlatIP,
        and saves both the binary index and the chunk metadata mapping to disk.
        """
        index_path, meta_path = self._get_index_paths(chunk_size)

        if not chunks:
            # Save empty index if no chunks
            index = faiss.IndexFlatIP(self.embedding_engine.dimension)
            faiss.write_index(index, str(index_path))
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump([], f)
            return 0

        texts = [c["chunk_text"] for c in chunks]
        embeddings = self.embedding_engine.embed_texts(texts)

        dimension = embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)
        index.add(embeddings)

        faiss.write_index(index, str(index_path))

        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=2)

        return len(chunks)

    def search(self, query: str, chunk_size: int, top_k: int) -> List[Dict[str, Any]]:
        """
        Searches the FAISS index for chunk_size with query string.
        Returns top-K retrieved chunks with similarity_score and rank.
        """
        index_path, meta_path = self._get_index_paths(chunk_size)

        if not index_path.exists() or not meta_path.exists():
            return []

        index = faiss.read_index(str(index_path))
        if index.ntotal == 0:
            return []

        with open(meta_path, "r", encoding="utf-8") as f:
            chunks = json.load(f)

        query_vector = self.embedding_engine.embed_query(query)
        effective_k = min(top_k, index.ntotal)

        # FAISS search
        similarities, indices = index.search(query_vector, effective_k)

        results = []
        for rank, (sim, idx) in enumerate(zip(similarities[0], indices[0]), start=1):
            if idx < 0 or idx >= len(chunks):
                continue
            chunk = dict(chunks[idx])
            chunk["similarity_score"] = round(float(sim), 4)
            chunk["rank"] = rank
            results.append(chunk)

        return results
