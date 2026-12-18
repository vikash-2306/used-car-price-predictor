"""SQLite logging for predictions.

Creates predictions.db with a `predictions` table and provides
init_db() and log_prediction() functions.
"""

import hashlib
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "predictions.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Open a read/write connection to the SQLite database."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    """Create the predictions table if it does not exist."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                input_hash TEXT NOT NULL,
                input_json TEXT NOT NULL,
                predicted_price_inr REAL NOT NULL,
                model_version TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def _hash_input(input_dict: dict) -> str:
    """SHA-256 hash of the sorted input dict (for dedup/audit)."""
    canonical = json.dumps(input_dict, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def log_prediction(
    input_dict: dict,
    predicted_price_inr: float,
    model_version: str,
    db_path: Path = DB_PATH,
) -> int:
    """Insert a prediction record and return the new row id."""
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        cursor = conn.execute(
            """
            INSERT INTO predictions
                (input_hash, input_json, predicted_price_inr, model_version, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                _hash_input(input_dict),
                json.dumps(input_dict, sort_keys=True),
                float(predicted_price_inr),
                model_version,
                datetime.now(UTC).isoformat(),
            ),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def count_predictions(db_path: Path = DB_PATH) -> int:
    """Return the total number of logged predictions."""
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT COUNT(*) AS c FROM predictions").fetchone()
        return row["c"] if row else 0
    finally:
        conn.close()
