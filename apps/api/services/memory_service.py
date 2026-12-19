import sqlite3
import uuid
from pathlib import Path
from datetime import datetime


DB_PATH = Path("data/conversations.db")


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_memory_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def create_session_id() -> str:
    return str(uuid.uuid4())


def save_message(session_id: str, role: str, content: str) -> None:
    init_memory_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO conversations (session_id, role, content, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (
            session_id,
            role,
            content,
            datetime.utcnow().isoformat(),
        ),
    )

    conn.commit()
    conn.close()


def get_history(session_id: str, limit: int = 6) -> list[dict]:
    init_memory_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT role, content, created_at
        FROM conversations
        WHERE session_id = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (session_id, limit),
    )

    rows = cursor.fetchall()
    conn.close()

    rows.reverse()

    return [
        {
            "role": role,
            "content": content,
            "created_at": created_at,
        }
        for role, content, created_at in rows
    ]


def build_history_context(session_id: str, limit: int = 6) -> str:
    history = get_history(session_id, limit=limit)

    if not history:
        return "No previous conversation."

    lines = []

    for message in history:
        role = message.get("role", "unknown")
        content = message.get("content", "")
        lines.append(f"{role.upper()}: {content}")

    return "\n".join(lines)


def clear_session(session_id: str) -> None:
    init_memory_db()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM conversations WHERE session_id = ?",
        (session_id,),
    )

    conn.commit()
    conn.close()
