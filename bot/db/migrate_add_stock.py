"""
Миграция: добавление поля stock в таблицу products
Запуск: python bot/db/migrate_add_stock.py
"""
import sqlite3
import sys
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "bot.db")


def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT stock FROM products LIMIT 1")
        print("OK: Kolonna stock uzhe sushchestvuet")
        return
    except sqlite3.OperationalError:
        pass

    print("Dobavlyayu kolonku stock...")
    cursor.execute("ALTER TABLE products ADD COLUMN stock INTEGER DEFAULT 0 CHECK(stock >= 0)")

    print("Ustanavlivayu nachalnye znacheniya (999 dlya vsekh tovarov)...")
    cursor.execute("UPDATE products SET stock = 999 WHERE stock IS NULL OR stock = 0")

    conn.commit()
    conn.close()
    print("OK: Migratsiya zavershena uspeshno!")


if __name__ == "__main__":
    migrate()
