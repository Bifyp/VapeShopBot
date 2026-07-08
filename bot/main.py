import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import validate_config, BOT_TOKEN
from db.database import init_db, close_db
from handlers import admin, admin_categories, admin_products, admin_promos, admin_orders, start, user_orders, admin_promo_codes, admin_settings, admin_users, admin_mass_ops

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stdout,
)
logging.getLogger("aiogram.event").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


async def main() -> None:
    validate_config()
    await init_db()

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(user_orders.router)
    dp.include_router(admin.router)
    dp.include_router(admin_categories.router)
    dp.include_router(admin_products.router)
    dp.include_router(admin_promos.router)
    dp.include_router(admin_promo_codes.router)
    dp.include_router(admin_settings.router)
    dp.include_router(admin_users.router)
    dp.include_router(admin_mass_ops.router)
    dp.include_router(admin_orders.router)

    logger.info("Bot starting…")
    try:
        await dp.start_polling(bot)
    finally:
        await close_db()
        await bot.session.close()
        logger.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())
