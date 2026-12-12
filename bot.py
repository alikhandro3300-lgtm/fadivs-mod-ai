from fastapi import FastAPI
from datetime import datetime

app = FastAPI(title="FADIVS MOD AI")

stats = {
    "messages": 0,
    "violations": 0,
    "status": "READY"
}

@app.get("/")
def home():
    return {
        "name": "FADIVS MOD AI",
        "status": "running",
        "message": "Moderation system is ready"
    }

@app.get("/stats")
def get_stats():
    return stats

@app.post("/analyze")
def analyze(data: dict):
    message = str(data.get("message", ""))
    stats["messages"] += 1

    result = {
        "message": message,
        "user": data.get("user", "unknown"),
        "violation": False,
        "reason": None,
        "time": datetime.now().isoformat()
    }

    if len(message) > 300:
        result["violation"] = True
        result["reason"] = "Long message"

    if result["violation"]:
        stats["violations"] += 1

    return result
