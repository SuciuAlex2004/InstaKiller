import numpy as np


def cosine_similarity(query_vector: np.ndarray, corpus_vectors: np.ndarray) -> np.ndarray:
    """Calculează similaritatea cosinus între căutare și postări."""
    q = np.asarray(query_vector).flatten()
    c = np.asarray(corpus_vectors)

    if c.size == 0:
        return np.array([])

    q_norm = np.linalg.norm(q)
    c_norms = np.linalg.norm(c, axis=1)

    denom = np.where(c_norms * q_norm == 0, 1e-10, c_norms * q_norm)
    return np.dot(c, q) / denom


def stable_top_k(scores: np.ndarray, post_ids: list[int], k: int) -> list[int]:
    """Ordonează descrescător după scor și crescător după post_id la egalitate."""
    scores = np.asarray(scores)
    ids = np.asarray(post_ids)

    if len(scores) == 0:
        return []

    # lexsort: ordonează după prima cheie (-scores = descrescător), apoi după a doua (ids = crescător)
    sorted_indices = np.lexsort((ids, -scores))
    return sorted_indices[:k].tolist()


def perform_search(
    query_vector: np.ndarray,
    posts: list[dict],
    corpus_embeddings: np.ndarray,
    limit: int
) -> list[dict]:
    """Funcție pură de căutare fără dependențe de FastAPI sau SQLite."""
    if not posts or corpus_embeddings.size == 0:
        return []

    scores = cosine_similarity(query_vector, corpus_embeddings)
    post_ids = [p["post_id"] for p in posts]
    top_indices = stable_top_k(scores, post_ids, limit)

    results = []
    for idx in top_indices:
        results.append({
            "post_id": posts[idx]["post_id"],
            "user_id": posts[idx]["user_id"],
            "content": posts[idx]["content"],
            "score": round(float(scores[idx]), 4),
        })

    return results