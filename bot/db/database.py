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
    stock: int = 0,
) -> int:
    db = await get_db()
    cur = await db.execute(
        """INSERT INTO products
           (category_id, brand, name, flavor, nicotine, puffs_or_pods, price, old_price, photo_id, badge, stock)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (category_id, brand, name, flavor, nicotine, puffs_or_pods, price, old_price, photo_id, badge, stock),
    )
    await db.commit()
    return cur.lastrowid


async def update_product(product_id: int, **kwargs: Any) -> None:
    db = await get_db()
    allowed = {
        "category_id", "brand", "name", "flavor", "nicotine",
        "puffs_or_pods", "price", "old_price", "photo_id", "badge", "active", "stock",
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


async def update_product_stock(product_id: int, stock: int) -> None:
    """Обновить остаток товара"""
    db = await get_db()
    await db.execute(
        "UPDATE products SET stock = ? WHERE id = ?", (stock, product_id)
    )
    await db.commit()


async def decrease_product_stock(product_id: int, quantity: int) -> bool:
    """Уменьшить остаток товара. Возвращает True если успешно, False если недостаточно товара"""
    db = await get_db()
    cur = await db.execute("SELECT stock FROM products WHERE id = ?", (product_id,))
    row = await cur.fetchone()
    if not row:
        return False
    current_stock = row[0]
    if current_stock < quantity:
        return False
    await db.execute(
        "UPDATE products SET stock = stock - ? WHERE id = ?", (quantity, product_id)
    )
    await db.commit()
    return True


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

    # Средний чек
    cur = await db.execute(
        "SELECT COALESCE(AVG(total), 0) FROM orders WHERE status IN ('confirmed','processing','delivered')"
    )
    stats["avg_order"] = (await cur.fetchone())[0]

    # Топ 5 товаров
    cur = await db.execute(
        """SELECT p.brand, p.name, SUM(oi.quantity) as total_sold
           FROM order_items oi
           JOIN products p ON oi.product_id = p.id
           JOIN orders o ON oi.order_id = o.id
           WHERE o.status IN ('confirmed','processing','delivered')
           GROUP BY oi.product_id
           ORDER BY total_sold DESC
           LIMIT 5"""
    )
    stats["top_products"] = [
        {"name": f"{r[0]} {r[1]}", "sold": r[2]}
        for r in await cur.fetchall()
    ]

    return stats


# --- Promo Codes ---

async def get_promo_code(code: str) -> Optional[Dict[str, Any]]:
    """Получить промокод по коду"""
    db = await get_db()
    cur = await db.execute(
        "SELECT * FROM promo_codes WHERE code = ? AND active = 1",
        (code.upper(),)
    )
    row = await cur.fetchone()
    return dict(row) if row else None


async def validate_promo_code(code: str, order_amount: float) -> tuple[bool, str, float]:
    """
    Валидировать промокод и вернуть (valid, message, discount_amount)
    """
    promo = await get_promo_code(code)

    if not promo:
        return False, "Промокод не найден или неактивен", 0.0

    # Проверка срока действия
    if promo.get("expires_at"):
        from datetime import datetime
        expires = datetime.fromisoformat(promo["expires_at"])
        if datetime.now() > expires:
            return False, "Промокод истек", 0.0

    # Проверка минимальной суммы
    if order_amount < promo.get("min_order_amount", 0):
        return False, f"Минимальная сумма заказа: {promo['min_order_amount']} zł", 0.0

    # Проверка лимита использований
    if promo.get("max_uses") and promo.get("used_count", 0) >= promo["max_uses"]:
        return False, "Промокод исчерпан", 0.0

    # Расчет скидки
    if promo["discount_type"] == "percent":
        discount = order_amount * (promo["discount_value"] / 100)
    else:  # fixed
        discount = promo["discount_value"]

    discount = min(discount, order_amount)  # Скидка не может быть больше суммы заказа

    return True, f"Скидка {promo['discount_value']}{'%' if promo['discount_type'] == 'percent' else ' zł'}", discount


async def use_promo_code(code: str) -> None:
    """Увеличить счетчик использований промокода"""
    db = await get_db()
    await db.execute(
        "UPDATE promo_codes SET used_count = used_count + 1 WHERE code = ?",
        (code.upper(),)
    )
    await db.commit()


async def get_all_promo_codes(active_only: bool = False) -> List[Dict[str, Any]]:
    """Получить все промокоды"""
    db = await get_db()
    if active_only:
        cur = await db.execute("SELECT * FROM promo_codes WHERE active = 1 ORDER BY created_at DESC")
    else:
        cur = await db.execute("SELECT * FROM promo_codes ORDER BY created_at DESC")
    return [dict(r) for r in await cur.fetchall()]


async def add_promo_code(
    code: str,
    discount_type: str,
    discount_value: float,
    min_order_amount: float = 0,
    max_uses: Optional[int] = None,
    expires_at: Optional[str] = None
) -> int:
    """Добавить новый промокод"""
    db = await get_db()
    cur = await db.execute(
        """INSERT INTO promo_codes (code, discount_type, discount_value, min_order_amount, max_uses, expires_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (code.upper(), discount_type, discount_value, min_order_amount, max_uses, expires_at)
    )
    await db.commit()
    return cur.lastrowid


async def update_promo_code(promo_id: int, **kwargs: Any) -> None:
    """Обновить промокод"""
    db = await get_db()
    allowed = {"code", "discount_type", "discount_value", "min_order_amount", "max_uses", "active", "expires_at"}
    fields = {k: v for k, v in kwargs.items() if k in allowed and v is not None}
    if not fields:
        return
    sets = ", ".join(f"{k} = ?" for k in fields)
    params = list(fields.values()) + [promo_id]
    await db.execute(f"UPDATE promo_codes SET {sets} WHERE id = ?", params)
    await db.commit()


async def delete_promo_code(promo_id: int) -> None:
    """Удалить промокод"""
    db = await get_db()
    await db.execute("DELETE FROM promo_codes WHERE id = ?", (promo_id,))
    await db.commit()


# --- User Management Extensions ---

async def search_user(query: str) -> List[Dict[str, Any]]:
    """Поиск пользователя по ID, username или имени"""
    db = await get_db()

    # Если query - число, ищем по tg_id
    if query.isdigit():
        cur = await db.execute(
            "SELECT * FROM users WHERE tg_id = ?",
            (int(query),)
        )
    else:
        # Иначе ищем по username или имени
        search_pattern = f"%{query}%"
        cur = await db.execute(
            """SELECT * FROM users
               WHERE username LIKE ? OR first_name LIKE ? OR last_name LIKE ?
               LIMIT 20""",
            (search_pattern, search_pattern, search_pattern)
        )

    return [dict(r) for r in await cur.fetchall()]


async def block_user(tg_id: int, blocked: bool = True) -> None:
    """Заблокировать/разблокировать пользователя"""
    db = await get_db()
    await db.execute(
        "UPDATE users SET blocked = ? WHERE tg_id = ?",
        (1 if blocked else 0, tg_id)
    )
    await db.commit()


async def is_user_blocked(tg_id: int) -> bool:
    """Проверить, заблокирован ли пользователь"""
    db = await get_db()
    cur = await db.execute(
        "SELECT blocked FROM users WHERE tg_id = ?",
        (tg_id,)
    )
    row = await cur.fetchone()
    return bool(row and row[0]) if row else False


async def get_orders_by_user(tg_id: int, limit: int = 10) -> List[Dict[str, Any]]:
    """Получить заказы пользователя"""
    db = await get_db()
    cur = await db.execute(
        """SELECT o.*,
           (SELECT json_group_array(json_object(
               'product_name', oi.product_name,
               'quantity', oi.quantity,
               'price', oi.price
           ))
           FROM order_items oi WHERE oi.order_id = o.id) as items
           FROM orders o
           WHERE o.tg_id = ?
           ORDER BY o.created_at DESC
           LIMIT ?""",
        (tg_id, limit)
    )
    orders = []
    for row in await cur.fetchall():
        order = dict(row)
        import json
        order["items"] = json.loads(order["items"]) if order.get("items") else []
        orders.append(order)
    return orders


# --- Broadcast Extensions ---

async def get_users_segment(segment: str) -> List[int]:
    """Получить список tg_id пользователей по сегменту"""
    db = await get_db()

    if segment == "all":
        cur = await db.execute("SELECT tg_id FROM users WHERE blocked = 0")
    elif segment == "with_orders":
        cur = await db.execute(
            """SELECT DISTINCT u.tg_id FROM users u
               JOIN orders o ON u.tg_id = o.tg_id
               WHERE u.blocked = 0 AND o.status IN ('confirmed','processing','delivered')"""
        )
    elif segment == "no_orders":
        cur = await db.execute(
            """SELECT u.tg_id FROM users u
               WHERE u.blocked = 0 AND u.tg_id NOT IN (
                   SELECT DISTINCT tg_id FROM orders
                   WHERE status IN ('confirmed','processing','delivered')
               )"""
        )
    elif segment == "active_7d":
        cur = await db.execute(
            """SELECT DISTINCT u.tg_id FROM users u
               JOIN orders o ON u.tg_id = o.tg_id
               WHERE u.blocked = 0 AND o.created_at >= datetime('now', '-7 days')"""
        )
    else:
        return []

    return [row[0] for row in await cur.fetchall()]


# --- Mass Operations ---

async def mass_update_prices(category_id: Optional[int], percent_change: float) -> int:
    """Массовое изменение цен (процент изменения, например: 10 = +10%, -5 = -5%)"""
    db = await get_db()

    if category_id:
        cur = await db.execute(
            """UPDATE products
               SET price = ROUND(price * (1 + ? / 100.0), 2)
               WHERE category_id = ? AND active = 1""",
            (percent_change, category_id)
        )
    else:
        cur = await db.execute(
            """UPDATE products
               SET price = ROUND(price * (1 + ? / 100.0), 2)
               WHERE active = 1""",
            (percent_change,)
        )

    await db.commit()
    return cur.rowcount


async def mass_update_stock(category_id: Optional[int], stock_value: int, mode: str = "set") -> int:
    """
    Массовое изменение остатков
    mode: 'set' - установить значение, 'add' - добавить, 'subtract' - вычесть
    """
    db = await get_db()

    if mode == "set":
        sql = "UPDATE products SET stock = ? WHERE active = 1"
        params = [stock_value]
    elif mode == "add":
        sql = "UPDATE products SET stock = stock + ? WHERE active = 1"
        params = [stock_value]
    elif mode == "subtract":
        sql = "UPDATE products SET stock = MAX(0, stock - ?) WHERE active = 1"
        params = [stock_value]
    else:
        return 0

    if category_id:
        sql += " AND category_id = ?"
        params.append(category_id)

    cur = await db.execute(sql, params)
    await db.commit()
    return cur.rowcount


async def export_data(table: str) -> List[Dict[str, Any]]:
    """Экспорт данных из таблицы"""
    db = await get_db()

    allowed_tables = ["users", "products", "orders", "categories", "promo_codes"]
    if table not in allowed_tables:
        return []

    if table == "orders":
        # Для заказов добавляем информацию о товарах
        cur = await db.execute(
            """SELECT o.*,
               (SELECT json_group_array(json_object(
                   'product_name', oi.product_name,
                   'quantity', oi.quantity,
                   'price', oi.price
               ))
               FROM order_items oi WHERE oi.order_id = o.id) as items
               FROM orders o
               ORDER BY o.created_at DESC"""
        )
    else:
        cur = await db.execute(f"SELECT * FROM {table}")

    rows = await cur.fetchall()
    result = []
    for row in rows:
        data = dict(row)
        if table == "orders" and data.get("items"):
            import json
            data["items"] = json.loads(data["items"])
        result.append(data)

    return result
