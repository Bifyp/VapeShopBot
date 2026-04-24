from fastapi import APIRouter, HTTPException, Header, Request
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "bot"))

from db.database import create_order, get_orders_by_user, get_order_by_id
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


@router.post("/create")
@limiter.limit("5/minute")
async def new_order(
    request: Request,
    body: CreateOrderRequest,
    x_telegram_init_data: Optional[str] = Header(None),
):
    tg_id = _extract_tg_id(x_telegram_init_data)
    items = [i.model_dump() for i in body.items]
    order_id = await create_order(tg_id, items, body.phone, body.address)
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
