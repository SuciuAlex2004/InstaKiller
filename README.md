# InstaKill — Starter Repo

Mini social-media platform. Mandatory backend: Python + FastAPI + SQLite (default) / PostgreSQL (allowed). See the full brief and grading rubric in `masterplan.md` (course root).

What the instructor provides (this starter):

- `app/main.py` — FastAPI hello-world with `GET /health`
- `app/db/database.py` — SQLite bootstrap (creates tables on startup)
- `app/domain/models.py` — `User` / `Post` schema
- `scripts/seed_db.py` — 5-10 synthetic users/posts
- `tests/test_health.py` — test skeleton

What it does **not** provide: the feed, ranking, ML models, search. Those are the team's work, in the following weeks.

## Running it

## Week 4 — Feed

`GET /feed?user_id=1&limit=20&strategy=for_you` returns up to 20 posts.
`limit` is 1..50; strategies are `for_you` (default) and `chronological`.
Unknown users return 404; missing/invalid parameters return 422.

Candidates come from followed authors, excluding own and already liked posts.
Users following nobody see all authors with the same exclusions; an exhausted
candidate pool returns an empty list. Both strategies use this pool.

The pure heap ranker uses score = 1.0 * freshness + 0.5 * affinity +
2.0 * popularity. Freshness = 1/(1 + max(age_hours, 0)/24), affinity = 1
for followed authors (otherwise 0), popularity = ln(1 + total likes).
Naive timestamps are UTC. The weights keep freshness bounded, provide a small
follow bonus and emphasize community engagement; they are manually chosen,
not formally evaluated. `now` is passed explicitly to the pure ranker.
Ranking is descending score; chronological is newest first. Ties use ascending
post_id. Chronological results omit score. No embeddings are used by the feed.

Ranking C candidates costs O(C log(k+1)) time and O(k) heap space; repository
materialization uses O(C + F) memory for candidates and F follows. A complete
request additionally scans the P posts and reads indexed follow/like data:
roughly O(P log(L+1) + L + F + C log(k+1)), with L likes. Thus total request
cost cannot honestly be expressed using C and k alone. Precompute per-post
like counts first to avoid repeated aggregation. The bootstrap adds follow/like
tables without resetting existing data. Seed is repeatable and preserves data.

Run `python -m scripts.seed_db` then `python -m pytest` from the repository root.
Tests use a temporary seeded database and do not load the search model.

```bash
pip install -e .
uvicorn app.main:app --reload
# other terminal:
curl localhost:8000/health

python scripts/seed_db.py
pytest
```

## Milestones (see masterplan.md for full details)

W1 Repo+API → W3 CRUD+DB → W4 Feed v0 → W7 Baseline+eval plan → W9 ML+pretrained feature → W11 Profile+optimize → W13 Feature freeze+E2E → W14 Red-team+Demo Day.

At the end of each week: a demonstrable commit/tag.


## In-Memory Search Index Strategy

- **Startup Indexing:** When the FastAPI application starts (`lifespan` handler), the `SearchEngine` queries all existing posts from the SQLite database via `get_all_posts()`, encodes their content into 384-dimensional embeddings using `all-MiniLM-L6-v2`, and stores the resulting NumPy matrix in RAM.
- **Refresh Strategy:** If a new post is created in the database during runtime, the index can be updated without restarting the app by invoking `search_engine.refresh_index()`, which re-fetches posts and rebuilds the embedding matrix.
