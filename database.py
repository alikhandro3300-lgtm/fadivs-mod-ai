import json
import sqlite3
from datetime import datetime, timezone

class Database:
    def __init__(self, path="fadivs_mod.db"):
        self.path = path
        with self._connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    username TEXT NOT NULL,
                    message TEXT NOT NULL,
                    flagged INTEGER NOT NULL,
                    severity TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    reasons TEXT NOT NULL
                )
            """)

    def _connect(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        return con

    def save_message(self, username, message, result):
        with self._connect() as con:
            con.execute(
                """INSERT INTO messages
                (created_at, username, message, flagged, severity, confidence, reasons)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    datetime.now(timezone.utc).isoformat(),
                    username,
                    message,
                    int(result["flagged"]),
                    result["severity"],
                    result["confidence"],
                    json.dumps(result["reasons"], ensure_ascii=False)
                )
            )

    def stats(self):
        with self._connect() as con:
            row = con.execute("""
                SELECT COUNT(*) AS total,
                       COALESCE(SUM(flagged), 0) AS flagged
                FROM messages
            """).fetchone()
        return {"messages": row["total"], "flagged": row["flagged"]}

    def recent(self, limit):
        with self._connect() as con:
            rows = con.execute(
                "SELECT * FROM messages ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._format(row) for row in rows]

    def flagged(self, limit):
        with self._connect() as con:
            rows = con.execute(
                "SELECT * FROM messages WHERE flagged=1 ORDER BY id DESC LIMIT ?",
                (limit,)
            ).fetchall()
        return [self._format(row) for row in rows]

    def _format(self, row):
        return {
            "id": row["id"],
            "created_at": row["created_at"],
            "user": row["username"],
            "message": row["message"],
            "flagged": bool(row["flagged"]),
            "severity": row["severity"],
            "confidence": row["confidence"],
            "reasons": json.loads(row["reasons"])
        }

    def clear(self):
        with self._connect() as con:
            con.execute("DELETE FROM messages")
