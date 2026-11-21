"""Seeds the InstaKill database with a handful of synthetic users and posts."""
from app.db.database import get_connection, init_db

USERS = ["alice", "bob", "carol", "dave", "erin"]
POSTS = [
    (1, "hello world, this is my first post"),
    (1, "does anyone else think the feed is chronological only? boring"),
    (2, "just shipped a cosine similarity search, feels great"),
    (3, "spam spam spam buy now click here"),
    (4, "benchmarking my ranker against popularity baseline today"),
    (5, "red-team week is going to be brutal, good luck everyone"),
]


def seed() -> None:
    init_db()
    with get_connection() as conn:
        for username in USERS:
            conn.execute(
                "INSERT OR IGNORE INTO user (username) VALUES (?)", (username,)
            )
        for user_id, content in POSTS:
            author_id = conn.execute("SELECT id FROM user WHERE username = ?", (USERS[user_id - 1],)).fetchone()[0]
            conn.execute(
                "INSERT INTO post (user_id, content) SELECT ?, ? WHERE NOT EXISTS (SELECT 1 FROM post WHERE user_id = ? AND content = ?)", (author_id, content, author_id, content)
            )
        users = {name: conn.execute("SELECT id FROM user WHERE username = ?", (name,)).fetchone()[0] for name in USERS}
        for follower, followed in [(1, 2), (1, 4), (2, 3), (3, 4)]:
            conn.execute("INSERT OR IGNORE INTO follow VALUES (?, ?)", (users[USERS[follower - 1]], users[USERS[followed - 1]]))
        for liker, post_number in [(1, 3), (2, 5), (3, 5), (4, 6), (5, 3)]:
            author, content = POSTS[post_number - 1]
            post_id = conn.execute("SELECT id FROM post WHERE user_id = ? AND content = ? ORDER BY id LIMIT 1", (users[USERS[author - 1]], content)).fetchone()[0]
            conn.execute('INSERT OR IGNORE INTO "like" (user_id, post_id) VALUES (?, ?)', (users[USERS[liker - 1]], post_id))
        conn.commit()
    print(f"Seeded {len(USERS)} users and {len(POSTS)} posts.")


if __name__ == "__main__":
    seed()
