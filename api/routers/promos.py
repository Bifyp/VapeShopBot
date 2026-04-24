from fastapi import APIRouter, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "bot"))

from db.database import get_promotions

router = APIRouter(prefix="/api/promos", tags=["promos"])
limiter = Limiter(key_func=get_remote_address)


@router.get("/")
@limiter.limit("60/minute")
async def get_promos(request: Request):
    return await get_promotions(active_only=True)
