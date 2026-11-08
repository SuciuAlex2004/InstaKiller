from app.db.database import get_connection


def get_feed_data(user_id):
    with get_connection() as conn:
        if conn.execute("SELECT 1 FROM user WHERE id = ?", (user_id,)).fetchone() is None:
            raise LookupError(f"User with ID {user_id} was not found.")
        followed = {row[0] for row in conn.execute("SELECT followed_id FROM follow WHERE follower_id = ?", (user_id,))}
        rows = conn.execute('''
            SELECT p.id AS post_id, p.user_id, p.content, p.created_at,
                   (SELECT COUNT(*) FROM "like" popularity WHERE popularity.post_id = p.id) AS likes
            FROM post p WHERE p.user_id != ?
            AND NOT EXISTS (SELECT 1 FROM "like" seen WHERE seen.user_id = ? AND seen.post_id = p.id)
            AND (NOT EXISTS (SELECT 1 FROM follow WHERE follower_id = ?)
                 OR p.user_id IN (SELECT followed_id FROM follow WHERE follower_id = ?))
        ''', (user_id, user_id, user_id, user_id)).fetchall()
    candidates = [{key: row[key] for key in ("post_id", "user_id", "content", "created_at")} for row in rows]
    return candidates, {"followed": followed, "likes": {row["post_id"]: row["likes"] for row in rows}}


def get_all_posts() -> list[dict]:
    """Citește toate postările din baza de date SQLite folosind conexiunea proiectului."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, user_id, content FROM post")
        rows = cursor.fetchall()

    return [
        {
            "post_id": row["id"],
            "user_id": row["user_id"],
            "content": row["content"]
        }
        for row in rows
    ]
