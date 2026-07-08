from fastapi import APIRouter, HTTPException, Header, Request
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from slowapi import Limiter
from slowapi.util import get_remote_address
import asyncio
import urllib.parse
import urllib.request

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "bot"))

from db.database import create_order, get_orders_by_user, get_order_by_id, get_product, decrease_product_stock
from config import BOT_TOKEN, ADMIN_IDS
from auth import verify_telegram_init_data

router = APIRouter(prefix="/api/orders", tags=["orders"])
limiter = Limiter(key_func=get_remote_address)


class OrderItem(BaseModel):
    product_id: int = Field(..., gt=0)
    name: str = Field(..., min_length=1, max_length=200)
    price: float = Field(..., gt=0, le=100000)
    quantity: int = Field(..., gt=0, le=100)


class CreateOrderRequest(BaseModel):
    items: List[OrderItem] = Field(..., min_length=1, max_length=50)
    address: str = Field(..., min_length=5, max_length=500)
    phone: str = Field(..., min_length=8, max_length=20)

    @field_validator("phone")
    @classmethod
    def clean_phone(cls, v: str) -> str:
        cleaned = v.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
        if not cleaned.startswith("+"):
            cleaned = "+" + cleaned
        return cleaned


def _extract_tg_id(init_data: Optional[str]) -> int:
    if not init_data:
        raise HTTPException(401, "No auth data")
    data = verify_telegram_init_data(init_data)
    import json
    user = json.loads(data.get("user", "{}"))
    tg_id = user.get("id")
    if not tg_id:
        raise HTTPException(401, "User not found")
    return tg_id


def _build_admin_order_text(order_id: int, tg_id: int, body: CreateOrderRequest) -> str:
    lines = [
        f"🛒 Новый заказ #{order_id}",
        f"👤 User ID: {tg_id}",
        f"📞 Телефон: {body.phone}",
        f"📍 Адрес: {body.address}",
        "",
        "📦 Товары:",
    ]
    total = 0.0
    for item in body.items:
        line_total = item.price * item.quantity
        total += line_total
        lines.append(f"• {item.name} × {item.quantity} — {line_total:.2f} zł")
    lines.append("")
    lines.append(f"💰 Итого: {total:.2f} zł")
    return "\n".join(lines)


def _send_admin_message_sync(admin_id: int, text: str) -> None:
    if not BOT_TOKEN:
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = urllib.parse.urlencode({"chat_id": str(admin_id), "text": text}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=8):
        pass


def _send_message_sync(chat_id: int, text: str) -> None:
    if not BOT_TOKEN:
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": str(chat_id),
        "text": text,
        "parse_mode": "HTML"
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=8):
        pass


async def _notify_admins(order_id: int, tg_id: int, body: CreateOrderRequest) -> None:
    if not ADMIN_IDS or not BOT_TOKEN:
        return
    text = _build_admin_order_text(order_id, tg_id, body)
    tasks = [asyncio.to_thread(_send_admin_message_sync, admin_id, text) for admin_id in ADMIN_IDS]
    await asyncio.gather(*tasks, return_exceptions=True)


def _build_user_order_text(order_id: int, body: CreateOrderRequest) -> str:
    lines = [
        f"✅ <b>Заказ #{order_id} принят!</b>",
        "",
        f"📞 Телефон: {body.phone}",
        f"📍 Адрес: {body.address}",
        "",
        "📦 <b>Товары:</b>",
    ]
    total = 0.0
    for item in body.items:
        line_total = item.price * item.quantity
        total += line_total
        lines.append(f"  • {item.name} × {item.quantity} — {line_total:.2f} zł")
    lines.append("")
    lines.append(f"💰 <b>Итого: {total:.2f} zł</b>")
    lines.append("")
    lines.append("⏳ Статус: <b>Ожидает подтверждения</b>")
    lines.append("")
    lines.append("Мы свяжемся с вами в ближайшее время для подтверждения заказа.")
    return "\n".join(lines)


async def _notify_user(order_id: int, tg_id: int, body: CreateOrderRequest) -> None:
    if not BOT_TOKEN:
        return
    text = _build_user_order_text(order_id, body)
    try:
        await asyncio.to_thread(_send_message_sync, tg_id, text)
    except Exception as e:
        print(f"Failed to notify user {tg_id}: {e}")


@router.post("/create")
@limiter.limit("100/minute")
async def new_order(
    request: Request,
    body: CreateOrderRequest,
    x_telegram_init_data: Optional[str] = Header(None),
):
    tg_id = _extract_tg_id(x_telegram_init_data)

    # Проверяем наличие товаров
    out_of_stock = []
    insufficient_stock = []

    for item in body.items:
        product = await get_product(item.product_id)
        if not product:
            raise HTTPException(404, f"Товар ID {item.product_id} не найден")

        stock = product.get("stock", 0)
        if stock == 0:
            out_of_stock.append(item.name)
        elif stock < item.quantity:
            insufficient_stock.append(f"{item.name} (доступно: {stock}, запрошено: {item.quantity})")

    if out_of_stock:
        raise HTTPException(400, f"Товары закончились: {', '.join(out_of_stock)}")

    if insufficient_stock:
        raise HTTPException(400, f"Недостаточно товара: {', '.join(insufficient_stock)}")

    # Уменьшаем остатки
    for item in body.items:
        success = await decrease_product_stock(item.product_id, item.quantity)
        if not success:
            raise HTTPException(400, f"Не удалось зарезервировать товар: {item.name}")

    items = [i.model_dump() for i in body.items]
    order_id = await create_order(tg_id, items, body.phone, body.address)

    # Уведомляем пользователя и админов
    await asyncio.gather(
        _notify_user(order_id, tg_id, body),
        _notify_admins(order_id, tg_id, body),
        return_exceptions=True
    )

    return {"order_id": order_id, "status": "pending"}


@router.get("/my")
@limiter.limit("30/minute")
async def my_orders(
    request: Request,
    x_telegram_init_data: Optional[str] = Header(None),
):
    tg_id = _extract_tg_id(x_telegram_init_data)
    return await get_orders_by_user(tg_id)


@router.get("/{order_id}")
@limiter.limit("30/minute")
async def get_order(
    request: Request,
    order_id: int,
    x_telegram_init_data: Optional[str] = Header(None),
):
    tg_id = _extract_tg_id(x_telegram_init_data)
    order = await get_order_by_id(order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    if order["tg_id"] != tg_id:
        raise HTTPException(403, "Access denied")
    return order
