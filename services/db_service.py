"""
Database Service — SQLite storage for generated posts and pipeline runs.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "posts.db")


def get_conn() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                topic       TEXT NOT NULL,
                final_post  TEXT NOT NULL,
                hashtags    TEXT,
                tone        TEXT,
                pipeline    TEXT,   -- JSON: all intermediate outputs
                created_at  TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_runs (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                topic          TEXT NOT NULL,
                step           TEXT NOT NULL,
                input_text     TEXT,
                output_text    TEXT,
                duration_ms    INTEGER,
                created_at     TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.commit()


def save_post(
    topic: str,
    final_post: str,
    hashtags: str,
    tone: str,
    pipeline: dict,
) -> int:
    """Save a completed post and return its ID."""
    with get_conn() as conn:
        cursor = conn.execute(
            """INSERT INTO posts (topic, final_post, hashtags, tone, pipeline)
               VALUES (?, ?, ?, ?, ?)""",
            (topic, final_post, hashtags, tone, json.dumps(pipeline)),
        )
        conn.commit()
        return cursor.lastrowid


def log_step(topic: str, step: str, input_text: str, output_text: str, duration_ms: int = 0):
    """Log an individual pipeline step."""
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO pipeline_runs (topic, step, input_text, output_text, duration_ms)
               VALUES (?, ?, ?, ?, ?)""",
            (topic, step, input_text[:2000], output_text[:5000], duration_ms),
        )
        conn.commit()


def get_recent_posts(limit: int = 20) -> list[dict]:
    """Fetch the most recent posts."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM posts ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]


def get_post_by_id(post_id: int) -> dict | None:
    """Fetch a single post by ID."""
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
        return dict(row) if row else None


# Auto-init on import
init_db()
