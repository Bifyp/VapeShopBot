import aiosqlite
import logging

logger = logging.getLogger(__name__)

async def migrate(db: aiosqlite.Connection) -> None:
    """Добавить настройки минимальной суммы заказа и времени работы"""
    try:
        await db.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            ("min_order_amount", "50"),
        )
        await db.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            ("working_hours", "Пн-Вс: 9:00-21:00"),
        )
        await db.commit()
        logger.info("Migration: added min_order_amount and working_hours settings")
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        raise