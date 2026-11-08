from copy import deepcopy
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.db import database
from app.main import app
from app.services.feed_service import DEFAULT_WEIGHTS, rank_feed
from scripts.seed_db import seed


def test_ranking():
    posts = [{"post_id": post_id, "user_id": 2, "created_at": "2026-01-01", "content": "test"} for post_id in [3, 1, 2]]
    signals = {"followed": {2}, "likes": {3: 2}}
    original = deepcopy((posts, signals, DEFAULT_WEIGHTS))
    now = datetime(2026, 1, 2, tzinfo=timezone.utc)
    results = rank_feed(posts, signals, now, DEFAULT_WEIGHTS, 3)
    assert [post["post_id"] for post in results] == [3, 1, 2]
    assert results == rank_feed(posts, signals, now, DEFAULT_WEIGHTS, 3)
    assert (posts, signals, DEFAULT_WEIGHTS) == original
    assert rank_feed([], signals, now, DEFAULT_WEIGHTS, 5) == []
    assert len(rank_feed(posts, signals, now, DEFAULT_WEIGHTS, 1)) == 1


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    seed()
    return TestClient(app)


def test_seeded_feed(client):
    response = client.get("/feed", params={"user_id": 1})
    assert response.status_code == 200
    assert [post["post_id"] for post in response.json()["posts"]] == [5]
    assert isinstance(response.json()["posts"][0]["score"], float)
    response = client.get("/feed?user_id=5&strategy=chronological&limit=50")
    posts = response.json()["posts"]
    assert [post["post_id"] for post in posts] == [1, 2, 4, 5]
    assert all("score" not in post for post in posts)
    assert client.get("/feed?user_id=999").status_code == 404


@pytest.mark.parametrize("query", ["", "user_id=x", "user_id=1&limit=0", "user_id=1&limit=51", "user_id=1&strategy=other"])
def test_validation(client, query):
    assert client.get("/feed?" + query).status_code == 422
