from datetime import datetime, timezone

import numpy as np

from app.db import database
from app.services.learned_feed import build_features, load_model, predict
from tests.test_feed import client


def test_golden_predictions():
    rows = np.array([
        [0.020159, 0.15, 0, 0.222999, 0.518748, 0.675891],
        [0.387413, 0.1, 0, 0.222999, 0, 0.164167],
        [0.023264, 0.1, 0, 0.222999, 0.459336, 0.651094],
    ])
    np.testing.assert_allclose(predict(load_model(), rows),
                               [0.329194, 0.017011, 0.189205], atol=1e-6)


def test_learned_endpoint(client):
    response = client.get('/feed?user_id=1&strategy=learned')
    assert response.status_code == 200
    posts = response.json()['posts']
    assert [post['post_id'] for post in posts] == [5]
    assert 0 <= posts[0]['score'] <= 1
    assert client.get('/feed?user_id=999&strategy=learned').status_code == 404


def test_signal_history():
    posts = [dict(post_id=1, user_id=2, created_at='2020-01-01'),
             dict(post_id=2, user_id=2, created_at='2020-01-01')]
    likes = [dict(post_id=1, user_id=1, created_at=None),
             dict(post_id=2, user_id=3, created_at='2024-01-01'),
             dict(post_id=2, user_id=4, created_at='2030-01-01')]
    features = build_features(posts, 1, posts, likes,
                              datetime(2024, 1, 2, tzinfo=timezone.utc), load_model())
    np.testing.assert_allclose(features[:, 1], [1, 1])
    np.testing.assert_allclose(features[:, 2], [0, 1])
    np.testing.assert_allclose(features[:, 4], [1, 1])
    assert np.isfinite(features).all()


def test_migration_preserves_legacy_likes(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', tmp_path / 'legacy.db')
    with database.get_connection() as conn:
        conn.executescript(database.SCHEMA)
        conn.execute("INSERT INTO user (id, username) VALUES (1, 'one'), (2, 'two')")
        conn.execute("INSERT INTO post (id, user_id, content) VALUES (1, 2, 'post')")
        conn.execute('INSERT INTO "like" VALUES (1, 1)')
    database.init_db()
    database.init_db()
    with database.get_connection() as conn:
        assert conn.execute('SELECT created_at FROM "like"').fetchone()[0] is None
        conn.execute('INSERT INTO "like" (user_id, post_id) VALUES (2, 1)')
        assert conn.execute('SELECT created_at FROM "like" WHERE user_id=2').fetchone()[0]
