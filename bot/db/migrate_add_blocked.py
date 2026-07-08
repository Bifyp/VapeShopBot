"""
Миграция: Добавление поля blocked для блокировки пользователей
"""
import aiosqlite
import asyncio


async def migrate():
    db = await aiosqlite.connect("bot.db")

    # Добавляем поле blocked в таблицу users
    try:
        await db.execute("ALTER TABLE users ADD COLUMN blocked INTEGER DEFAULT 0")
        await db.commit()
        print("OK: Added blocked field to users table")
    except Exception as e:
        print(f"WARNING: Field blocked already exists or error: {e}")

    await db.close()


if __name__ == "__main__":
    asyncio.run(migrate())
