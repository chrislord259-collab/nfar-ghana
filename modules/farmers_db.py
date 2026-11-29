"""Farmer registrations and weekly message records, stored in a local SQLite file (data/farmers.db).

The file holds phone numbers: keep it private and never commit it to GitHub (it is in .gitignore).
"""

from __future__ import annotations

import datetime as dt
import os
import sqlite3
from pathlib import Path

import pandas as pd

from modules.weekly_messages import Broadcast, Farmer

ROOT = Path(__file__).resolve().parents[1]

SCHEMA = """
CREATE TABLE IF NOT EXISTS farmers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    location TEXT NOT NULL,
    region TEXT NOT NULL,
    crops TEXT NOT NULL DEFAULT '',
    language TEXT NOT NULL,
    sms_opt_in INTEGER NOT NULL DEFAULT 1,
    voice_opt_in INTEGER NOT NULL DEFAULT 0,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS broadcasts (
    week TEXT NOT NULL,
    location TEXT NOT NULL,
    language TEXT NOT NULL,
    english TEXT NOT NULL,
    text TEXT NOT NULL,
    audio_file TEXT,
    ready INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (week, location, language)
);
CREATE TABLE IF NOT EXISTS deliveries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    week TEXT NOT NULL,
    farmer_id INTEGER NOT NULL,
    channel TEXT NOT NULL,
    status TEXT NOT NULL,
    provider_id TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    UNIQUE (week, farmer_id, channel)
);
"""


class DuplicatePhoneError(Exception):
    pass


def db_path() -> Path:
    custom = os.getenv("GCI_DB_PATH", "").strip()
    return Path(custom) if custom else ROOT / "data" / "farmers.db"


def connect() -> sqlite3.Connection:
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def add_farmer(full_name: str, phone: str, location: str, region: str, crops: list[str], language: str,
               sms_opt_in: bool, voice_opt_in: bool) -> int:
    with connect() as conn:
        try:
            cur = conn.execute(
                "INSERT INTO farmers (full_name, phone, location, region, crops, language, sms_opt_in, voice_opt_in, created_at)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (full_name[:80], phone, location, region, ",".join(crops), language, int(sms_opt_in), int(voice_opt_in), _now()),
            )
        except sqlite3.IntegrityError as err:
            raise DuplicatePhoneError("This phone number is already registered.") from err
        return int(cur.lastrowid)


def list_farmers(active_only: bool = True) -> list[Farmer]:
    sql = "SELECT * FROM farmers" + (" WHERE active = 1" if active_only else "") + " ORDER BY id"
    with connect() as conn:
        rows = conn.execute(sql).fetchall()
    return [
        Farmer(r["id"], r["full_name"], r["phone"], r["location"], r["language"], bool(r["sms_opt_in"]), bool(r["voice_opt_in"]))
        for r in rows
    ]


def farmers_table() -> pd.DataFrame:
    with connect() as conn:
        return pd.read_sql_query(
            "SELECT id, full_name AS name, phone, location, region, language, crops, sms_opt_in AS sms, "
            "voice_opt_in AS voice, active, created_at AS registered FROM farmers ORDER BY id",
            conn,
        )


def set_active(farmer_id: int, active: bool) -> None:
    with connect() as conn:
        conn.execute("UPDATE farmers SET active = ? WHERE id = ?", (int(active), farmer_id))


def delete_farmer(farmer_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM farmers WHERE id = ?", (farmer_id,))
        conn.execute("DELETE FROM deliveries WHERE farmer_id = ?", (farmer_id,))


def get_broadcasts(week: str) -> list[Broadcast]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM broadcasts WHERE week = ?", (week,)).fetchall()
    return [Broadcast(r["location"], r["language"], r["english"], r["text"], r["audio_file"], bool(r["ready"])) for r in rows]


def save_broadcast(week: str, b: Broadcast) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO broadcasts (week, location, language, english, text, audio_file, ready) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (week, b.location, b.language, b.english, b.text, b.audio_file, int(b.ready)),
        )


def done_keys(week: str) -> set[str]:
    """farmer|channel pairs already attempted this week (sent, sending or failed)."""
    with connect() as conn:
        rows = conn.execute("SELECT farmer_id, channel FROM deliveries WHERE week = ?", (week,)).fetchall()
    return {f"{r['farmer_id']}|{r['channel']}" for r in rows}


def claim(week: str, farmer_id: int, channel: str) -> bool:
    """Reserve a delivery before sending, so a farmer never gets the same message twice in a week."""
    with connect() as conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO deliveries (week, farmer_id, channel, status, created_at) VALUES (?, ?, ?, 'sending', ?)",
            (week, farmer_id, channel, _now()),
        )
        return cur.rowcount == 1


def finish(week: str, farmer_id: int, channel: str, status: str, provider_id: str | None = None, error: str | None = None) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE deliveries SET status = ?, provider_id = ?, error = ? WHERE week = ? AND farmer_id = ? AND channel = ?",
            (status, provider_id, (error or "")[:300] or None, week, farmer_id, channel),
        )


def clear_failed(week: str) -> int:
    """Allow failed deliveries of this week to be retried."""
    with connect() as conn:
        return conn.execute("DELETE FROM deliveries WHERE week = ? AND status = 'failed'", (week,)).rowcount


def deliveries_table(week: str) -> pd.DataFrame:
    with connect() as conn:
        return pd.read_sql_query(
            "SELECT d.created_at AS time, f.full_name AS farmer, f.phone, d.channel, d.status, d.error "
            "FROM deliveries d LEFT JOIN farmers f ON f.id = d.farmer_id WHERE d.week = ? ORDER BY d.id",
            conn,
            params=(week,),
        )
