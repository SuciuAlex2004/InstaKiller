from app.db.database import get_connection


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