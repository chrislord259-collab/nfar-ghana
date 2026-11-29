from __future__ import annotations
from datetime import datetime, timezone
from modules import portal_db

def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def ensure_schema():
    with portal_db.connect() as conn:
        conn.executescript('''
        CREATE TABLE IF NOT EXISTS marketplace_listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller_user_id INTEGER, seller_name TEXT NOT NULL,
            seller_phone TEXT NOT NULL, crop TEXT NOT NULL,
            quantity REAL NOT NULL, unit TEXT NOT NULL,
            price_per_unit REAL NOT NULL, location TEXT NOT NULL,
            description TEXT DEFAULT '', status TEXT NOT NULL DEFAULT 'Available',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS marketplace_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL, buyer_user_id INTEGER,
            buyer_name TEXT NOT NULL, buyer_phone TEXT NOT NULL,
            requested_quantity REAL NOT NULL, message TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Pending', created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(listing_id) REFERENCES marketplace_listings(id)
        );
        CREATE INDEX IF NOT EXISTS idx_market_listings_status ON marketplace_listings(status);
        CREATE INDEX IF NOT EXISTS idx_market_orders_listing ON marketplace_orders(listing_id);
        ''')

def create_listing(*, seller_user_id, seller_name, seller_phone, crop, quantity,
                   unit, price_per_unit, location, description=''):
    ensure_schema()
    with portal_db.connect() as conn:
        cur = conn.execute('''INSERT INTO marketplace_listings
        (seller_user_id, seller_name, seller_phone, crop, quantity, unit,
         price_per_unit, location, description, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Available', ?)''',
        (seller_user_id, seller_name.strip(), seller_phone.strip(), crop,
         float(quantity), unit, float(price_per_unit), location.strip(),
         description.strip(), _now()))
        return int(cur.lastrowid)

def get_listings(status='Available', search=''):
    ensure_schema()
    sql = 'SELECT * FROM marketplace_listings WHERE status = ?'
    params = [status]
    if search.strip():
        term = '%' + search.strip() + '%'
        sql += ' AND (crop LIKE ? OR location LIKE ? OR description LIKE ?)'
        params.extend([term, term, term])
    sql += ' ORDER BY created_at DESC'
    with portal_db.connect() as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]

def get_seller_listings(user_id):
    ensure_schema()
    with portal_db.connect() as conn:
        return [dict(r) for r in conn.execute(
            'SELECT * FROM marketplace_listings WHERE seller_user_id = ? ORDER BY created_at DESC',
            (user_id,)).fetchall()]

def update_listing_status(listing_id, user_id, status):
    ensure_schema()
    with portal_db.connect() as conn:
        cur = conn.execute('UPDATE marketplace_listings SET status = ? WHERE id = ? AND seller_user_id = ?',
                           (status, int(listing_id), user_id))
        return cur.rowcount > 0

def create_order(*, listing_id, buyer_user_id, buyer_name, buyer_phone,
                 requested_quantity, message=''):
    ensure_schema()
    with portal_db.connect() as conn:
        listing = conn.execute('SELECT id, status FROM marketplace_listings WHERE id = ?',
                               (int(listing_id),)).fetchone()
        if not listing or listing['status'] != 'Available':
            raise ValueError('This produce listing is no longer available.')
        cur = conn.execute('''INSERT INTO marketplace_orders
        (listing_id, buyer_user_id, buyer_name, buyer_phone, requested_quantity,
         message, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, 'Pending', ?, ?)''',
        (int(listing_id), buyer_user_id, buyer_name.strip(), buyer_phone.strip(),
         float(requested_quantity), message.strip(), _now(), _now()))
        return int(cur.lastrowid)

def get_seller_orders(user_id):
    ensure_schema()
    with portal_db.connect() as conn:
        rows = conn.execute('''SELECT o.*, l.crop, l.quantity AS listed_quantity,
        l.unit, l.location AS farm_location FROM marketplace_orders o
        JOIN marketplace_listings l ON l.id = o.listing_id
        WHERE l.seller_user_id = ? ORDER BY o.created_at DESC''', (user_id,)).fetchall()
        return [dict(r) for r in rows]

def get_buyer_orders(user_id):
    ensure_schema()
    with portal_db.connect() as conn:
        rows = conn.execute('''SELECT o.*, l.crop, l.unit, l.price_per_unit,
        l.location, l.seller_name, l.seller_phone FROM marketplace_orders o
        JOIN marketplace_listings l ON l.id = o.listing_id
        WHERE o.buyer_user_id = ? ORDER BY o.created_at DESC''', (user_id,)).fetchall()
        return [dict(r) for r in rows]

def update_order_status(order_id, seller_user_id, status):
    ensure_schema()
    with portal_db.connect() as conn:
        cur = conn.execute('''UPDATE marketplace_orders SET status = ?, updated_at = ?
        WHERE id = ? AND listing_id IN
        (SELECT id FROM marketplace_listings WHERE seller_user_id = ?)''',
        (status, _now(), int(order_id), seller_user_id))
        return cur.rowcount > 0
