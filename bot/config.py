import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
ADMIN_IDS: List[int] = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
DB_PATH: str = os.getenv("DB_PATH", "bot.db")
WEBAPP_URL: str = os.getenv("WEBAPP_URL", "")
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

ORDER_STATUSES = ["pending", "confirmed", "processing", "delivered", "cancelled"]
ORDER_STATUS_LABELS = {
    "pending": "⏳ Ожидает",
    "confirmed": "✅ Подтверждён",
    "processing": "📦 В обработке",
    "delivered": "🚚 Доставлен",
    "cancelled": "❌ Отменён",
}
BADGES = ["HIT", "NEW", "SALE"]


def validate_config() -> None:
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is required in .env")
    if not ADMIN_IDS:
        raise ValueError("ADMIN_IDS is required in .env")
