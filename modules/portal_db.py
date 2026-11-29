"""N-FAR farmer portal, reports and services persistence (SQLite)."""
from __future__ import annotations
import datetime as dt
import hashlib
import hmac
import os
import secrets
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPLOAD_DIR = ROOT / "data" / "uploads"
SCHEMA = """
CREATE TABLE IF NOT EXISTS portal_users (
 id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL,
 email TEXT NOT NULL UNIQUE, phone TEXT NOT NULL DEFAULT '',
 location TEXT NOT NULL DEFAULT '', region TEXT NOT NULL DEFAULT '',
 crops TEXT NOT NULL DEFAULT '', password_hash TEXT NOT NULL,
 role TEXT NOT NULL DEFAULT 'farmer', active INTEGER NOT NULL DEFAULT 1,
 created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS farmer_reports (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
 reporter_name TEXT NOT NULL, phone TEXT NOT NULL DEFAULT '',
 location TEXT NOT NULL, category TEXT NOT NULL, description TEXT NOT NULL,
 photo_path TEXT, audio_path TEXT, status TEXT NOT NULL DEFAULT 'Received',
 admin_response TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL,
 FOREIGN KEY(user_id) REFERENCES portal_users(id)
);
CREATE TABLE IF NOT EXISTS service_listings (
 id INTEGER PRIMARY KEY AUTOINCREMENT, provider_name TEXT NOT NULL,
 phone TEXT NOT NULL, category TEXT NOT NULL, title TEXT NOT NULL,
 description TEXT NOT NULL, location TEXT NOT NULL, price_info TEXT NOT NULL DEFAULT '',
 active INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS service_requests (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
 requester_name TEXT NOT NULL, phone TEXT NOT NULL, service_id INTEGER,
 service_title TEXT NOT NULL, category TEXT NOT NULL, location TEXT NOT NULL,
 details TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'New', created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_log (
 id INTEGER PRIMARY KEY AUTOINCREMENT, actor TEXT NOT NULL, action TEXT NOT NULL,
 details TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reports_status ON farmer_reports(status);
CREATE INDEX IF NOT EXISTS idx_services_category ON service_listings(category);
"""

def db_path() -> Path:
    return Path(os.getenv("NFAR_PORTAL_DB_PATH", str(ROOT / "data" / "nfar_portal.db")))

def connect():
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(SCHEMA)
    return conn

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def hash_password(password: str, salt: bytes | None = None) -> str:
    if len(password) < 10:
        raise ValueError("Use a password with at least 10 characters.")
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return f"{salt.hex()}${digest.hex()}"

def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 310_000)
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False

def create_user(full_name, email, password, phone="", location="", region="", crops=""):
    email = email.strip().lower()
    if not email or "@" not in email:
        raise ValueError("Enter a valid email address.")
    pw_hash = hash_password(password)
    with connect() as con:
        try:
            cur = con.execute(
                """INSERT INTO portal_users
                (full_name,email,phone,location,region,crops,password_hash,created_at)
                VALUES (?,?,?,?,?,?,?,?)""",
                (full_name.strip()[:100], email, phone.strip()[:30], location.strip()[:100],
                 region.strip()[:100], crops[:500], pw_hash, now()))
        except sqlite3.IntegrityError as exc:
            raise ValueError("An account with this email already exists. Please sign in.") from exc
        return int(cur.lastrowid)

def authenticate(email, password, role="farmer"):
    with connect() as con:
        row = con.execute("SELECT * FROM portal_users WHERE email=? AND role=? AND active=1",
                          (email.strip().lower(), role)).fetchone()
    if row and verify_password(password, row["password_hash"]):
        return {k: row[k] for k in ("id","full_name","email","phone","location","region","crops","role")}
    return None

def bootstrap_admin():
    """Create or update the configured administrator account."""

    email = os.getenv("NFAR_ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("NFAR_ADMIN_PASSWORD", "")

    if not email or not password or len(password) < 10:
        return False

    pw_hash = hash_password(password)

    with connect() as con:
        con.execute("""
            INSERT INTO portal_users
                (full_name, email, password_hash, role, created_at)
            VALUES (?, ?, ?, 'admin', ?)
            ON CONFLICT(email) DO UPDATE SET
                full_name = excluded.full_name,
                password_hash = excluded.password_hash,
                role = 'admin',
                active = 1
        """, (
            os.getenv("NFAR_ADMIN_NAME", "N-FAR Administrator"),
            email,
            pw_hash,
            now()
        ))

    return True

def add_report(user, reporter_name, phone, location, category, description, photo_path=None, audio_path=None):
    with connect() as con:
        cur = con.execute("""INSERT INTO farmer_reports
          (user_id,reporter_name,phone,location,category,description,photo_path,audio_path,created_at)
          VALUES (?,?,?,?,?,?,?,?,?)""",
          (user.get("id") if user else None, reporter_name[:100], phone[:30], location[:100],
           category[:80], description[:4000], photo_path, audio_path, now()))
        return int(cur.lastrowid)

def list_user_reports(user_id):
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM farmer_reports WHERE user_id=? ORDER BY id DESC", (int(user_id),)
        ).fetchall()]

def list_reports():
    with connect() as con:
        return [dict(r) for r in con.execute("""SELECT r.*,u.email FROM farmer_reports r
          LEFT JOIN portal_users u ON u.id=r.user_id ORDER BY r.id DESC""").fetchall()]

def update_report(report_id, status, response=""):
    allowed = {"Received","Under review","Referred to extension officer","Resolved"}
    if status not in allowed:
        raise ValueError("Invalid report status.")
    with connect() as con:
        con.execute("UPDATE farmer_reports SET status=?,admin_response=? WHERE id=?",
                    (status, response[:2000], int(report_id)))

def list_services(active_only=True):
    with connect() as con:
        sql = "SELECT * FROM service_listings" + (" WHERE active=1" if active_only else "") + " ORDER BY id DESC"
        return [dict(r) for r in con.execute(sql).fetchall()]

def add_service(provider_name, phone, category, title, description, location, price_info=""):
    with connect() as con:
        cur = con.execute("""INSERT INTO service_listings
          (provider_name,phone,category,title,description,location,price_info,created_at)
          VALUES (?,?,?,?,?,?,?,?)""",
          (provider_name[:100],phone[:30],category[:80],title[:150],description[:1500],
           location[:100],price_info[:150],now()))
        return int(cur.lastrowid)

def set_service_active(service_id, active):
    with connect() as con:
        con.execute("UPDATE service_listings SET active=? WHERE id=?", (int(active),int(service_id)))

def add_service_request(user, requester_name, phone, service, location, details):
    with connect() as con:
        cur = con.execute("""INSERT INTO service_requests
          (user_id,requester_name,phone,service_id,service_title,category,location,details,created_at)
          VALUES (?,?,?,?,?,?,?,?,?)""",
          (user.get("id") if user else None, requester_name[:100], phone[:30],
           service.get("id"), service.get("title","")[:150], service.get("category","")[:80],
           location[:100], details[:1500], now()))
        return int(cur.lastrowid)

def list_service_requests():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT * FROM service_requests ORDER BY id DESC").fetchall()]

def set_request_status(request_id, status):
    if status not in {"New","Contacted","In progress","Completed","Cancelled"}:
        raise ValueError("Invalid request status.")
    with connect() as con:
        con.execute("UPDATE service_requests SET status=? WHERE id=?", (status,int(request_id)))

def list_users():
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT id,full_name,email,phone,location,region,crops,role,active,created_at FROM portal_users ORDER BY id DESC"
        ).fetchall()]

def set_user_active(user_id, active):
    with connect() as con:
        con.execute("UPDATE portal_users SET active=? WHERE id=? AND role='farmer'", (int(active),int(user_id)))

def stats():
    with connect() as con:
        return {
            "farmers": con.execute("SELECT COUNT(*) FROM portal_users WHERE role='farmer' AND active=1").fetchone()[0],
            "reports": con.execute("SELECT COUNT(*) FROM farmer_reports").fetchone()[0],
            "open_reports": con.execute("SELECT COUNT(*) FROM farmer_reports WHERE status NOT IN ('Resolved')").fetchone()[0],
            "services": con.execute("SELECT COUNT(*) FROM service_listings WHERE active=1").fetchone()[0],
            "requests": con.execute("SELECT COUNT(*) FROM service_requests").fetchone()[0],
        }

def log_action(actor, action, details=""):
    with connect() as con:
        con.execute("INSERT INTO audit_log(actor,action,details,created_at) VALUES (?,?,?,?)",
                    (actor[:120],action[:100],details[:1000],now()))
