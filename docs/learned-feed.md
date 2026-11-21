# Learned feed

Request `GET /feed?user_id=1&strategy=learned&limit=20`.
The existing candidate exclusions and follow filtering apply. Results are
descending sigmoid score in [0, 1], with ascending post_id for ties.
The default strategy remains for_you; chronological omits scores.

The packaged app/models/like_model.npz is loaded once per process. Restart
after replacing it. NumPy is required. The notebook's golden rows are tested.

Six features use the exported constants and normalization. Freshness and age
use post creation time. Activity counts the requesting user's likes. Lifetime
counts all known likes. Popularity counts timestamped likes in the last 365
days. Global maxima include all posts available at request time, not only the
candidate pool. Future posts and timestamped future likes are excluded.

Affinity is the fraction of the user's liked posts belonging to the candidate
author. Authors act as single categories because this application has no post
genres or tags. This adaptation differs from MovieLens genre affinity, and the
MovieLens ranking metrics do not establish accuracy on these posts.

Startup adds a nullable created_at column to existing like tables and a trigger
that timestamps subsequent inserts. Legacy likes retain unknown timestamps:
they contribute to activity, affinity and lifetime, but not recent popularity.
The database is migrated on normal application startup without resetting data.

Run `python -m pip install -e .` and `python -m pytest` in the application
environment. Prediction is vectorized. Signal aggregation scans posts and
likes; top-k selection uses a heap. No training runs during feed requests.
