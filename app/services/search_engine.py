import numpy as np
from app.adapters.embedding_adapter import EmbeddingAdapter
from app.db.repository import get_all_posts
from app.services.search_service import perform_search


class SearchEngine:
    def __init__(self):
        self.adapter = None
        self.posts = []
        self.corpus_embeddings = np.array([])

    def initialize(self):
        """Încărcat la pornirea aplicației."""
        self.adapter = EmbeddingAdapter()
        self.refresh_index()

    def refresh_index(self):
        """Generează indexul din memorie pe baza datelor din SQLite."""
        self.posts = get_all_posts()
        if self.posts:
            texts = [p["content"] for p in self.posts]
            self.corpus_embeddings = self.adapter.encode(texts)
        else:
            self.corpus_embeddings = np.array([])

    def search(self, query: str, limit: int) -> list[dict]:
        query_vector = self.adapter.encode(query)
        return perform_search(query_vector, self.posts, self.corpus_embeddings, limit)


# Instanță unică (Singleton)
search_engine = SearchEngine()