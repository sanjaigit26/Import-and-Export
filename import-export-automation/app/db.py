import sqlite3
from datetime import datetime
from pathlib import Path

from .config import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                text_excerpt TEXT,
                extracted_json TEXT NOT NULL,
                country TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def insert_document(original_filename: str, stored_filename: str, text_excerpt: str, extracted_json: str, country: str) -> int:
    created_at = datetime.utcnow().isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO documents (original_filename, stored_filename, text_excerpt, extracted_json, country, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (original_filename, stored_filename, text_excerpt, extracted_json, country, created_at),
        )
        return cur.lastrowid


def list_documents() -> list[sqlite3.Row]:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM documents ORDER BY id DESC").fetchall()


def get_document(doc_id: int) -> sqlite3.Row | None:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()


def update_extracted_json(doc_id: int, extracted_json: str, country: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE documents SET extracted_json = ?, country = ? WHERE id = ?",
            (extracted_json, country, doc_id),
        )
