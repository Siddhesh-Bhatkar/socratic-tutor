import sqlite3
from datetime import datetime

DB_PATH = "conversations.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY,
                session_id TEXT,
                user_message TEXT,
                ai_response TEXT,
                timestamp DATETIME
            )
        """)
        conn.commit()


def save_conversation(session_id: str, user_msg: str, ai_response: str):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO conversations (session_id, user_message, ai_response, timestamp) VALUES (?, ?, ?, ?)",
            (session_id, user_msg, ai_response, datetime.utcnow()),
        )
        conn.commit()


def get_history(session_id: str) -> list[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM conversations WHERE session_id = ? ORDER BY timestamp ASC",
            (session_id,),
        ).fetchall()
    return [dict(row) for row in rows]
