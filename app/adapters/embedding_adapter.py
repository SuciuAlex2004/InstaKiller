import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingAdapter:
    """Isolează încărcarea și generarea de vectori cu SentenceTransformers."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: list[str] | str) -> np.ndarray:
        return self.model.encode(texts, convert_to_numpy=True)