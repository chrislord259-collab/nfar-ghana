"""Farm business and profitability records for N-FAR Ghana."""
from __future__ import annotations

from modules import portal_db


def ensure_schema() -> None:
    """Create the financial-records table without changing existing tables."""
    with portal_db.connect() as con:
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS farm_financial_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_key TEXT,
                record_type TEXT NOT NULL CHECK(record_type IN ('Income', 'Expense')),
                crop TEXT NOT NULL DEFAULT '',
                category TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                amount REAL NOT NULL CHECK(amount >= 0),
                quantity REAL,
                unit TEXT NOT NULL DEFAULT '',
                location TEXT NOT NULL DEFAULT '',
                season TEXT NOT NULL DEFAULT '',
                record_date TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES portal_users(id)
            );
            CREATE INDEX IF NOT EXISTS idx_finance_user_date
                ON farm_financial_records(user_id, record_date);
            CREATE INDEX IF NOT EXISTS idx_finance_session_date
                ON farm_financial_records(session_key, record_date);
            """
        )


def add_record(owner: dict, session_key: str, record_type: str, crop: str,
               category: str, description: str, amount: float, quantity: float | None,
               unit: str, location: str, season: str, record_date: str) -> int:
    if record_type not in {"Income", "Expense"}:
        raise ValueError("Choose Income or Expense.")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if not owner and not session_key:
        raise ValueError("The current session could not be identified.")
    with portal_db.connect() as con:
        cur = con.execute(
            """
            INSERT INTO farm_financial_records
            (user_id, session_key, record_type, crop, category, description,
             amount, quantity, unit, location, season, record_date, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(owner["id"]) if owner else None,
                None if owner else session_key,
                record_type, crop[:100], category[:80], description[:500],
                float(amount), quantity, unit[:40], location[:100], season[:80],
                record_date, portal_db.now()
            )
        )
        return int(cur.lastrowid)


def list_records(owner: dict, session_key: str) -> list[dict]:
    ensure_schema()
    with portal_db.connect() as con:
        if owner:
            rows = con.execute(
                """SELECT * FROM farm_financial_records
                   WHERE user_id=? ORDER BY record_date DESC, id DESC""",
                (int(owner["id"]),)
            ).fetchall()
        else:
            rows = con.execute(
                """SELECT * FROM farm_financial_records
                   WHERE user_id IS NULL AND session_key=?
                   ORDER BY record_date DESC, id DESC""",
                (session_key,)
            ).fetchall()
    return [dict(row) for row in rows]


def delete_record(owner: dict, session_key: str, record_id: int) -> bool:
    with portal_db.connect() as con:
        if owner:
            cur = con.execute(
                "DELETE FROM farm_financial_records WHERE id=? AND user_id=?",
                (int(record_id), int(owner["id"]))
            )
        else:
            cur = con.execute(
                """DELETE FROM farm_financial_records
                   WHERE id=? AND user_id IS NULL AND session_key=?""",
                (int(record_id), session_key)
            )
        return cur.rowcount > 0
