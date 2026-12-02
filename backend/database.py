
import sqlite3
import json

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "fruitscan.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_db():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_name TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            probabilities TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

    print("FRUITSCAN AI database initialized successfully!")


def save_scan(image_name, result):
    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO scan_history (
            image_name,
            prediction,
            confidence,
            probabilities
        )
        VALUES (?, ?, ?, ?)
    """, (
        image_name,
        result["prediction"],
        result["confidence"],
        json.dumps(result["probabilities"])
    ))

    connection.commit()

    scan_id = cursor.lastrowid

    connection.close()

    return scan_id


def get_all_scans():
    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM scan_history
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    scans = []

    for row in rows:
        scan = dict(row)
        scan["probabilities"] = json.loads(
            scan["probabilities"]
        )
        scans.append(scan)

    return scans


def clear_history():
    connection = get_connection()

    connection.execute("DELETE FROM scan_history")
    connection.commit()

    connection.close()
