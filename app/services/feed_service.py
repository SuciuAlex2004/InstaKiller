from datetime import datetime, timezone
from heapq import nlargest
from math import log1p

from app.db.repository import get_feed_data


DEFAULT_WEIGHTS = {"freshness": 1.0, "affinity": 0.5, "popularity": 2.0}


def timestamp(value):
    parsed = datetime.fromisoformat(value) if isinstance(value, str) else value
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed


def rank_feed(candidates, signals, now, weights, limit):
    if limit < 1:
        return []
    def scored():
        for post in candidates:
            age = max(0.0, (timestamp(now) - timestamp(post["created_at"])).total_seconds() / 3600)
            score = (
                weights["freshness"] / (1 + age / 24)
                + weights["affinity"] * int(post["user_id"] in signals["followed"])
                + weights["popularity"] * log1p(signals["likes"].get(post["post_id"], 0))
            )
            yield {**post, "score": score}
    return nlargest(limit, scored(), key=lambda post: (post["score"], -post["post_id"]))


def build_feed(user_id, limit, strategy):
    candidates, signals = get_feed_data(user_id)
    if strategy == "chronological":
        return nlargest(limit, candidates, key=lambda post: (timestamp(post["created_at"]), -post["post_id"]))
    if strategy == "learned":
        from app.services.learned_feed import rank_learned

        return rank_learned(candidates, user_id, datetime.now(timezone.utc), limit)
    return rank_feed(candidates, signals, datetime.now(timezone.utc), DEFAULT_WEIGHTS, limit)
