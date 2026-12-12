from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from database import Database
from moderation import ModerationEngine

app = FastAPI(
    title="FADIVS MOD AI",
    description="TikTok LIVE chat moderation review backend",
    version="1.0.0",
)

database = Database()
moderator = ModerationEngine()


class AnalyzeRequest(BaseModel):
    user: str = Field(default="unknown", min_length=1, max_length=100)
    message: str = Field(default="", max_length=5000)
    room: str = Field(default="fadivs-live", min_length=1, max_length=100)


@app.get("/")
def home() -> dict[str, str]:
    return {
        "name": "FADIVS MOD AI",
        "status": "running",
        "message": "Moderation review API is ready",
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze")
def analyze(data: AnalyzeRequest) -> dict[str, Any]:
    username = data.user.strip() or "unknown"
    message = data.message.strip()

    if not message:
        raise HTTPException(status_code=422, detail="Message cannot be empty")

    result = moderator.analyze(
        user=username,
        message=message,
        room=data.room,
    )
    database.save_message(username, message, result)

    # Keep these aliases for compatibility with the starter test file.
    result["violation"] = result["flagged"]
    result["reason"] = "; ".join(result["reasons"]) if result["reasons"] else None
    result["time"] = datetime.now(timezone.utc).isoformat()
    return result


@app.get("/stats")
def get_stats() -> dict[str, int]:
    return database.stats()


@app.get("/recent")
def get_recent(limit: int = Query(default=20, ge=1, le=100)) -> list[dict[str, Any]]:
    return database.recent(limit)


@app.get("/review")
def get_review(limit: int = Query(default=20, ge=1, le=100)) -> list[dict[str, Any]]:
    return database.flagged(limit)


@app.post("/history/clear")
def clear_history() -> dict[str, str]:
    database.clear()
    moderator.clear_history()
    return {"status": "cleared"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("bot:app", host="0.0.0.0", port=8000, reload=True)
