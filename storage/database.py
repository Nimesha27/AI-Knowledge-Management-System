import sqlite3
from pathlib import Path


DB_PATH = Path("data/lunim.db")


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS organisations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'member',
            organisation_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (organisation_id) REFERENCES organisations(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            organisation_id INTEGER NOT NULL,
            source TEXT NOT NULL DEFAULT 'notion',
            metadata TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (organisation_id) REFERENCES organisations(id)
        )
    """)

    conn.commit()
    conn.close()