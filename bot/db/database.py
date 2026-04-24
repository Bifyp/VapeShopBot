import aiosqlite
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

from .models import SCHEMA, DEFAULT_SETTINGS

logger = logging.getLogger(__name__)

_pool: Optional[aiosqlite.Connection] = None
_settings_cache: Dict[str, tuple[str, datetime]] = {}
_cache_ttl = timedelta(minutes=5)


async def get_db() -> aiosqlite.Connection:
    global _pool
    if _pool is None:
        from config import DB_PATH
        _pool = await aiosqlite.connect(DB_PATH)
        _pool.row_factory = aiosqlite.Row
        await _pool.execute("PRAGMA journal_mode=WAL")
        await _pool.execute("PRAGMA synchronous=NORMAL")
        await _pool.execute("PRAGMA foreign_keys=ON")
        await _pool.execute("PRAGMA cache_size=-64000")
    return _pool


async def close_db() -> None:
    global _pool
    if _pool:
        await _pool.close()
        _pool = None


async def init_db() -> None:
    db = await get_db()
    await db.executescript(SCHEMA)
    for key, value in DEFAULT_SETTINGS.items():
        await db.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            (key, value),
        )
    await db.commit()
    logger.info("Database initialized")


# --- Settings ---

async def get_setting(key: str) -> Optional[str]:
    if key in _settings_cache:
        value, cached_at = _settings_cache[key]
        if datetime.now() - cached_at < _cache_ttl:
            return value
    db = await get_db()
    cur = await db.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = await cur.fetchone()
    value = row[0] if row else None
    _settings_cache[key] = (value, datetime.now())
    return value


async def update_setting(key: str, value: str) -> None:
    db = await get_db()
    await db.execute(
        "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value)
    )
    await db.commit()
    _settings_cache.pop(key, None)


# --- Users ---

async def get_or_create_user(
    tg_id: int,
    username: Optional[str] = None,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
) -> Dict[str, Any]:
    db = await get_db()
    cur = await db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
    row = await cur.fetchone()
    if not row:
        await db.execute(
            "INSERT INTO users (tg_id, username, first_name, last_name) VALUES (?, ?, ?, ?)",
            (tg_id, username, first_name, last_name),
        )
        await db.commit()
        cur = await db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,))
        row = await cur.fetchone()
    return dict(row)


# --- Categories ---

async def get_categories(active_only: bool = True) -> List[Dict[str, Any]]:
    db = await get_db()
    if active_only:
        cur = await db.execute(
            "SELECT * FROM categories WHERE active = 1 ORDER BY sort_order, name"
        )
    else:
        cur = await db.execute("SELECT * FROM categories ORDER BY sort_order, name")
    return [dict(r) for r in await cur.fetchall()]


async def get_category(category_id: int) -> Optional[Dict[str, Any]]:
    db = await get_db()
    cur = await db.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
    row = await cur.fetchone()
    return dict(row) if row else None


async def add_category(name: str, slug: str, sort_order: int = 0) -> int:
    db = await get_db()
    # Check if slug exists and make it unique
    original_slug = slug
    counter = 1
    while True:
        cur = await db.execute("SELECT id FROM categories WHERE slug = ?", (slug,))
        if not await cur.fetchone():
            break
        slug = f"{original_slug}-{counter}"
        counter += 1

    cur = await db.execute(
        "INSERT INTO categories (name, slug, sort_order) VALUES (?, ?, ?)",
        (name, slug, sort_order),
    )
    await db.commit()
    return cur.lastrowid


async def update_category(category_id: int, **kwargs: Any) -> None:
    db = await get_db()
    allowed = {"name", "slug", "sort_order", "active"}
    fields = {k: v for k, v in kwargs.items() if k in allowed and v is not None}
    if not fields:
        return
    sets = ", ".join(f"{k} = ?" for k in fields)
    params = list(fields.values()) + [category_id]
    await db.execute(f"UPDATE categories SET {sets} WHERE id = ?", params)
    await db.commit()


async def delete_category(category_id: int) -> None:
    db = await get_db()
    await db.execute("DELETE FROM categories WHERE id = ?", (category_id,))
    await db.commit()


async def count_products_in_category(category_id: int) -> int:
    db = await get_db()
    cur = await db.execute(
        "SELECT COUNT(*) FROM products WHERE category_id = ? AND active = 1",
        (category_id,),
    )
    return (await cur.fetchone())[0]


# --- Products ---

async def get_products(
    category_id: Optional[int] = None,
    active_only: bool = True,
    limit: int = 100,
    offset: int = 0,
) -> List[Dict[str, Any]]:
    db = await get_db()
    conditions = []
    params: list = []
    if category_id is not None:
        conditions.append("category_id = ?")
        params.append(category_id)
    if active_only:
        conditions.append("active = 1")
    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    cur = await db.execute(
        f"SELECT * FROM products {where} ORDER BY created_at DESC LIMIT ? OFFSET ?",
        params + [limit, offset],
    )
    return [dict(r) for r in await cur.fetchall()]


async def get_product(product_id: int) -> Optional[Dict[str, Any]]:
    db = await get_db()
    cur = await db.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = await cur.fetchone()
    return dict(row) if row else None


async def search_products(query: str, limit: int = 20) -> List[Dict[str, Any]]:
    db = await get_db()
    pattern = f"%{query}%"
    cur = await db.execute(
        """SELECT * FROM products
           WHERE active = 1 AND (brand LIKE ? OR name LIKE ? OR flavor LIKE ?)
           ORDER BY brand, name LIMIT ?""",
        (pattern, pattern, pattern, limit),
    )
    return [dict(r) for r in await cur.fetchall()]


async def add_product(
    category_id: int,
    brand: str,
    name: str,
    price: float,
    flavor: Optional[str] = None,
    nicotine: Optional[str] = None,
    puffs_or_pods: Optional[str] = None,
    old_price: Optional[float] = None,
    photo_id: Optional[str] = None,
    badge: Optional[str] = None,
) -> int:
    db = await get_db()
    cur = await db.execute(
        """INSERT INTO products
           (category_id, brand, name, flavor, nicotine, puffs_or_pods, price, old_price, photo_id, badge)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (category_id, brand, name, flavor, nicotine, puffs_or_pods, price, old_price, photo_id, badge),
    )
    await db.commit()
    return cur.lastrowid


async def update_product(product_id: int, **kwargs: Any) -> None:
    db = await get_db()
    allowed = {
        "category_id", "brand", "name", "flavor", "nicotine",
        "puffs_or_pods", "price", "old_price", "photo_id", "badge", "active",
    }
    fields = {k: v for k, v in kwargs.items() if k in allowed and v is not None}
    if not fields:
        return
    sets = ", ".join(f"{k} = ?" for k in fields)
    params = list(fields.values()) + [product_id]
    await db.execute(f"UPDATE products SET {sets} WHERE id = ?", params)
    await db.commit()


async def delete_product(product_id: int) -> None:
    db = await get_db()
    await db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    await db.commit()


# --- Promotions ---

async def get_promotions(active_only: bool = True) -> List[Dict[str, Any]]:
    db = await get_db()
    if active_only:
        cur = await db.execute(
            "SELECT * FROM promotions WHERE active = 1 ORDER BY sort_order"
        )
    else:
        cur = await db.execute("SELECT * FROM promotions ORDER BY sort_order")
    return [dict(r) for r in await cur.fetchall()]


async def add_promotion(title: str, description: str = "", icon: str = "🔥") -> int:
    db = await get_db()
    cur = await db.execute(
        "INSERT INTO promotions (title, description, icon) VALUES (?, ?, ?)",
        (title, description, icon),
    )
    await db.commit()
    return cur.lastrowid


async def update_promotion(promo_id: int, **kwargs: Any) -> None:
    db = await get_db()
    allowed = {"title", "description", "icon", "active", "sort_order"}
    fields = {k: v for k, v in kwargs.items() if k in allowed and v is not None}
    if not fields:
        return
    sets = ", ".join(f"{k} = ?" for k in fields)
    params = list(fields.values()) + [promo_id]
    await db.execute(f"UPDATE promotions SET {sets} WHERE id = ?", params)
    await db.commit()


async def delete_promotion(promo_id: int) -> None:
    db = await get_db()
    await db.execute("DELETE FROM promotions WHERE id = ?", (promo_id,))
    await db.commit()


# --- Orders ---

async def create_order(
    tg_id: int,
    items: List[Dict[str, Any]],
    phone: str,
    address: str,
) -> int:
    db = await get_db()
    total = sum(item["price"] * item["quantity"] for item in items)
    cur = await db.execute(
        "INSERT INTO orders (tg_id, phone, address, total) VALUES (?, ?, ?, ?)",
        (tg_id, phone, address, total),
    )
    order_id = cur.lastrowid
    for item in items:
        await db.execute(
            """INSERT INTO order_items (order_id, product_id, product_name, quantity, price)
               VALUES (?, ?, ?, ?, ?)""",
            (order_id, item["product_id"], item["name"], item["quantity"], item["price"]),
        )
    await db.commit()
    return order_id


async def get_orders_by_user(tg_id: int, limit: int = 20) -> List[Dict[str, Any]]:
    db = await get_db()
    cur = await db.execute(
        "SELECT * FROM orders WHERE tg_id = ? ORDER BY created_at DESC LIMIT ?",
        (tg_id, limit),
    )
    orders = [dict(r) for r in await cur.fetchall()]
    for order in orders:
        cur2 = await db.execute(
            "SELECT * FROM order_items WHERE order_id = ?", (order["id"],)
        )
        order["items"] = [dict(i) for i in await cur2.fetchall()]
    return orders


async def get_all_orders(
    limit: int = 50, status: Optional[str] = None
) -> List[Dict[str, Any]]:
    db = await get_db()
    if status:
        cur = await db.execute(
            "SELECT * FROM orders WHERE status = ? ORDER BY created_at DESC LIMIT ?",
            (status, limit),
        )
    else:
        cur = await db.execute(
            "SELECT * FROM orders ORDER BY created_at DESC LIMIT ?", (limit,)
        )
    orders = [dict(r) for r in await cur.fetchall()]
    for order in orders:
        cur2 = await db.execute(
            "SELECT * FROM order_items WHERE order_id = ?", (order["id"],)
        )
        order["items"] = [dict(i) for i in await cur2.fetchall()]
    return orders


async def get_order_by_id(order_id: int) -> Optional[Dict[str, Any]]:
    db = await get_db()
    cur = await db.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    row = await cur.fetchone()
    if not row:
        return None
    order = dict(row)
    cur2 = await db.execute(
        "SELECT * FROM order_items WHERE order_id = ?", (order_id,)
    )
    order["items"] = [dict(i) for i in await cur2.fetchall()]
    return order


async def update_order_status(order_id: int, status: str) -> None:
    db = await get_db()
    await db.execute(
        "UPDATE orders SET status = ? WHERE id = ?", (status, order_id)
    )
    await db.commit()


# --- Stats ---

async def get_stats() -> Dict[str, Any]:
    db = await get_db()
    stats: Dict[str, Any] = {}

    cur = await db.execute("SELECT COUNT(*) FROM users")
    stats["total_users"] = (await cur.fetchone())[0]

    cur = await db.execute("SELECT COUNT(*) FROM products WHERE active = 1")
    stats["active_products"] = (await cur.fetchone())[0]

    cur = await db.execute("SELECT COUNT(*) FROM categories WHERE active = 1")
    stats["active_categories"] = (await cur.fetchone())[0]

    cur = await db.execute("SELECT COUNT(*) FROM orders")
    stats["total_orders"] = (await cur.fetchone())[0]

    cur = await db.execute(
        "SELECT status, COUNT(*) FROM orders GROUP BY status"
    )
    stats["orders_by_status"] = {r[0]: r[1] for r in await cur.fetchall()}

    cur = await db.execute(
        "SELECT COALESCE(SUM(total), 0) FROM orders WHERE status IN ('confirmed','processing','delivered')"
    )
    stats["revenue"] = (await cur.fetchone())[0]

    cur = await db.execute(
        "SELECT COUNT(*) FROM orders WHERE created_at >= datetime('now', '-1 day')"
    )
    stats["orders_24h"] = (await cur.fetchone())[0]

    return stats
