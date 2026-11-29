"""Harvest traceability data storage for N-FAR Ghana."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from datetime import datetime, date
import uuid

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "harvest_traceability.db"


def _connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS harvest_batches (
                batch_id TEXT PRIMARY KEY,
                farmer_name TEXT NOT NULL,
                farmer_phone TEXT,
                farm_location TEXT NOT NULL,
                crop TEXT NOT NULL,
                variety TEXT,
                quantity REAL NOT NULL,
                unit TEXT NOT NULL,
                harvest_date TEXT NOT NULL,
                production_method TEXT,
                pesticide_used TEXT,
                storage_condition TEXT,
                destination TEXT,
                notes TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS harvest_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_id TEXT NOT NULL,
                event_date TEXT NOT NULL,
                event_type TEXT NOT NULL,
                location TEXT,
                details TEXT,
                recorded_by TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(batch_id) REFERENCES harvest_batches(batch_id)
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_harvest_events_batch ON harvest_events(batch_id)")


def create_batch(data: dict) -> str:
    init_db()
    batch_id = "NFAR-" + uuid.uuid4().hex[:8].upper()
    created_at = datetime.now().isoformat(timespec="seconds")
    with _connect() as conn:
        conn.execute("""
            INSERT INTO harvest_batches (
                batch_id, farmer_name, farmer_phone, farm_location, crop, variety,
                quantity, unit, harvest_date, production_method, pesticide_used,
                storage_condition, destination, notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            batch_id, data["farmer_name"].strip(), data.get("farmer_phone", "").strip(),
            data["farm_location"].strip(), data["crop"].strip(), data.get("variety", "").strip(),
            float(data["quantity"]), data["unit"], data["harvest_date"],
            data.get("production_method", ""), data.get("pesticide_used", ""),
            data.get("storage_condition", ""), data.get("destination", ""),
            data.get("notes", "").strip(), created_at
        ))
    return batch_id


def get_batch(batch_id: str):
    init_db()
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM harvest_batches WHERE UPPER(batch_id)=UPPER(?)",
            (batch_id.strip(),)
        ).fetchone()
    return dict(row) if row else None


def list_batches(limit: int = 500):
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM harvest_batches ORDER BY created_at DESC LIMIT ?",
            (int(limit),)
        ).fetchall()
    return [dict(row) for row in rows]


def add_event(batch_id: str, event_date: str, event_type: str, location: str,
              details: str, recorded_by: str = ""):
    init_db()
    with _connect() as conn:
        exists = conn.execute(
            "SELECT 1 FROM harvest_batches WHERE UPPER(batch_id)=UPPER(?)",
            (batch_id.strip(),)
        ).fetchone()
        if not exists:
            raise ValueError("Harvest batch was not found.")
        conn.execute("""
            INSERT INTO harvest_events (
                batch_id, event_date, event_type, location, details, recorded_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            batch_id.strip().upper(), event_date, event_type, location.strip(),
            details.strip(), recorded_by.strip(), datetime.now().isoformat(timespec="seconds")
        ))


def get_events(batch_id: str):
    init_db()
    with _connect() as conn:
        rows = conn.execute("""
            SELECT event_date, event_type, location, details, recorded_by
            FROM harvest_events
            WHERE UPPER(batch_id)=UPPER(?)
            ORDER BY event_date DESC, event_id DESC
        """, (batch_id.strip(),)).fetchall()
    return [dict(row) for row in rows]
