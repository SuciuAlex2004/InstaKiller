from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, status

from app.db.database import init_db
from app.services.feed_service import build_feed
from app.services.search_engine import search_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Pornește baza de date și inițializează căutarea semantică în memorie
    init_db()
    search_engine.initialize()
    yield


app = FastAPI(title="InstaKill", lifespan=lifespan)


@app.get("/feed")
def feed(
    user_id: int = Query(...),
    limit: int = Query(20, ge=1, le=50),
    strategy: Literal["for_you", "chronological", "learned"] = "for_you",
):
    try:
        posts = build_feed(user_id, limit, strategy)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"user_id": user_id, "strategy": strategy, "posts": posts}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/search")
def search_posts(
    q: str = Query(..., min_length=1, description="Căutarea semantică"),
    limit: int = Query(10, ge=1, le=20, description="Numărul de rezultate (1..20)"),
):
    q_clean = q.strip()
    if not q_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query parameter 'q' cannot be empty or whitespace.",
        )

    results = search_engine.search(q_clean, limit)
    return {
        "query": q_clean,
        "results": results,
    }
