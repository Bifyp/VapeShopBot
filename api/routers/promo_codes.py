from fastapi import APIRouter, HTTPException, Header, Request
from pydantic import BaseModel
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "bot"))

from db.database import validate_promo_code
from auth import verify_telegram_init_data

router = APIRouter(prefix="/api/promo-codes", tags=["promo-codes"])
limiter = Limiter(key_func=get_remote_address)


class ValidatePromoRequest(BaseModel):
    code: str
    order_amount: float


@router.post("/validate")
@limiter.limit("30/minute")
async def validate_promo(
    request: Request,
    body: ValidatePromoRequest,
    x_telegram_init_data: Optional[str] = Header(None),
):
    """Проверить промокод"""
    if not x_telegram_init_data:
        raise HTTPException(401, "No auth data")

    try:
        verify_telegram_init_data(x_telegram_init_data)
    except:
        raise HTTPException(401, "Invalid auth data")

    valid, message, discount = await validate_promo_code(body.code, body.order_amount)

    return {
        "valid": valid,
        "message": message,
        "discount": discount,
        "final_amount": body.order_amount - discount if valid else body.order_amount
    }
