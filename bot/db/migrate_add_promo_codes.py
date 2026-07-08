"""
Миграция: добавление таблицы promo_codes
Запуск: python bot/db/migrate_add_promo_codes.py
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "bot.db")


def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT code FROM promo_codes LIMIT 1")
        print("OK: Tablitsa promo_codes uzhe sushchestvuet")
        return
    except sqlite3.OperationalError:
        pass

    print("Sozdayu tablitsu promo_codes...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS promo_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL UNIQUE,
            discount_type TEXT NOT NULL CHECK(discount_type IN ('percent', 'fixed')),
            discount_value REAL NOT NULL CHECK(discount_value > 0),
            min_order_amount REAL DEFAULT 0,
            max_uses INTEGER DEFAULT NULL,
            used_count INTEGER DEFAULT 0,
            active INTEGER DEFAULT 1,
            expires_at TIMESTAMP DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_promo_codes_code ON promo_codes(code)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_promo_codes_active ON promo_codes(active)")

    print("Dobavlyayu testovyy promokod WELCOME10...")
    cursor.execute("""
        INSERT INTO promo_codes (code, discount_type, discount_value, min_order_amount)
        VALUES ('WELCOME10', 'percent', 10, 50)
    """)

    conn.commit()
    conn.close()
    print("OK: Migratsiya zavershena uspeshno!")


if __name__ == "__main__":
    migrate()
