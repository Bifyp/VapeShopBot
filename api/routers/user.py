from fastapi import APIRouter, HTTPException, Header, Request
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "bot"))

from db.database import get_or_create_user
from auth import verify_telegram_init_data

router = APIRouter(prefix="/api/user", tags=["user"])
limiter = Limiter(key_func=get_remote_address)


@router.get("/me")
@limiter.limit("30/minute")
async def get_me(
    request: Request,
    x_telegram_init_data: Optional[str] = Header(None),
):
    if not x_telegram_init_data:
        raise HTTPException(401, "No auth data")
    data = verify_telegram_init_data(x_telegram_init_data)
    import json
    tg_user = json.loads(data.get("user", "{}"))
    tg_id = tg_user.get("id")
    if not tg_id:
        raise HTTPException(401, "User not found")
    user = await get_or_create_user(
        tg_id,
        tg_user.get("username"),
        tg_user.get("first_name"),
        tg_user.get("last_name"),
    )
    return user
