from fastapi import APIRouter
from typing import Dict

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "bot"))

from db.database import get_setting

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("/")
async def get_settings() -> Dict[str, str]:
    """Получить настройки магазина"""
    return {
        "shop_name": await get_setting("shop_name") or "MMM.PL",
        "currency": await get_setting("currency") or "zł",
        "delivery_info": await get_setting("delivery_info") or "Доставка 24ч по Польше",
        "min_free_delivery": await get_setting("min_free_delivery") or "200",
        "min_order_amount": await get_setting("min_order_amount") or "50",
        "working_hours": await get_setting("working_hours") or "Пн-Вс: 9:00-21:00",
    }
