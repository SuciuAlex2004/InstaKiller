from collections import Counter
from functools import lru_cache
from heapq import nlargest
from pathlib import Path

import numpy as np

from app.db.database import get_connection
from app.services.feed_service import timestamp


FEATURES = ["freshness", "affinity", "popularity", "activity", "lifetime", "age"]
MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "like_model.npz"


@lru_cache(maxsize=1)
def load_model():
    with np.load(MODEL_PATH, allow_pickle=False) as archive:
        saved = dict(archive)
    if saved["features"].tolist() != FEATURES:
        raise ValueError("Unexpected learned model feature order")
    return saved


def predict(saved, features):
    values = (features - saved["mu"]) / saved["sd"]
    hidden = np.tanh(values @ saved["W1"] + saved["b1"])
    scores = (hidden @ saved["W2"] + saved["b2"])[:, 0]
    return 1.0 / (1.0 + np.exp(-np.clip(scores, -60, 60)))


def build_features(candidates, user_id, posts, likes, now, saved):
    now_seconds = timestamp(now).timestamp()
    catalogue = {post["post_id"]: post for post in posts
                 if timestamp(post["created_at"]).timestamp() <= now_seconds}
    recent = Counter()
    lifetime = Counter()
    authors = Counter()
    activity = 0
    window = float(saved["popularity_days"]) * 86400
    for like in likes:
        post = catalogue.get(like["post_id"])
        if post is None:
            continue
        liked_at = like["created_at"]
        when = timestamp(liked_at).timestamp() if liked_at else None
        if when is not None and when >= now_seconds:
            continue
        lifetime[like["post_id"]] += 1
        if when is not None and when >= now_seconds - window:
            recent[like["post_id"]] += 1
        if like["user_id"] == user_id:
            activity += 1
            authors[post["user_id"]] += 1
    max_recent = max(max(recent.values(), default=0), 1)
    max_lifetime = max(max(lifetime.values(), default=0), 1)
    age_days = np.array([
        max(0.0, (now_seconds - timestamp(post["created_at"]).timestamp()) / 86400)
        for post in candidates
    ])
    return np.column_stack([
        0.5 ** (age_days / float(saved["half_life_days"])),
        [authors[post["user_id"]] / max(activity, 1) for post in candidates],
        [recent[post["post_id"]] / max_recent
         for post in candidates],
        np.full(len(candidates), min(1.0, np.log1p(activity) / np.log1p(saved["activity_cap"]))),
        [np.log1p(lifetime[post["post_id"]]) / np.log1p(max_lifetime)
         for post in candidates],
        np.minimum(1.0, age_days / float(saved["age_cap_days"])),
    ])


def rank_learned(candidates, user_id, now, limit):
    candidates = [post for post in candidates if timestamp(post["created_at"]) <= timestamp(now)]
    if not candidates or limit < 1:
        return []
    with get_connection() as conn:
        posts = [dict(row) for row in conn.execute(
            "SELECT id AS post_id, user_id, created_at FROM post")]
        likes = [dict(row) for row in conn.execute(
            'SELECT user_id, post_id, created_at FROM "like"')]
    saved = load_model()
    features = build_features(candidates, user_id, posts, likes, now, saved)
    scores = predict(saved, features)
    ranked = ({**post, "score": float(score)} for post, score in zip(candidates, scores))
    return nlargest(limit, ranked, key=lambda post: (post["score"], -post["post_id"]))
