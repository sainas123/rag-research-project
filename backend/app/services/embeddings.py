import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Union

class EmbeddingEngine:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        # Load local model
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_embedding_dimension()

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Embeds a list of text strings and returns a float32 numpy array of shape (N, dimension).
        Vectors are L2-normalized so inner product equals cosine similarity.
        """
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)
        embeddings = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
        return embeddings.astype(np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        """
        Embeds a single query string and returns a float32 numpy array of shape (1, dimension).
        """
        embeddings = self.model.encode([query], convert_to_numpy=True, normalize_embeddings=True)
        return embeddings.astype(np.float32)
