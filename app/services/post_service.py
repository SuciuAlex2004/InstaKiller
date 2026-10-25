from datetime import datetime, timezone
from app.domain.models import Post, User


def create_post_draft(author: User, content: str) -> Post:
    """
    Validăm și pregătim un obiect Post înainte de salvare.
    Aceasta este o funcție curată de Application Service (fără HTTP, fără SQL).
    """
    if author.id is None:
        raise ValueError("Autorul trebuie să aibă un ID valid.")

    cleaned_content = content.strip()
    if not cleaned_content:
        raise ValueError("Conținutul postării nu poate fi gol.")

    if len(cleaned_content) > 280:
        raise ValueError("Conținutul postării nu poate depăși 280 de caractere.")

    return Post(
        user_id=author.id,
        content=cleaned_content,
        created_at=datetime.now(timezone.utc),
    )