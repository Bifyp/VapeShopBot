import hmac
import hashlib
import json
import time
from urllib.parse import parse_qsl

from fastapi import HTTPException, Header
from typing import Optional
import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
AUTH_MAX_AGE = int(os.getenv("AUTH_MAX_AGE", 86400))


def verify_telegram_init_data(init_data: str) -> dict:
    parsed = dict(parse_qsl(init_data))
    received_hash = parsed.pop("hash", None)
    if not received_hash:
        raise HTTPException(status_code=401, detail="Missing hash")

    if "auth_date" in parsed:
        auth_date = int(parsed["auth_date"])
        if time.time() - auth_date > AUTH_MAX_AGE:
            raise HTTPException(status_code=401, detail="Auth data expired")

    data_check = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
    secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
    calculated = hmac.new(secret, data_check.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(calculated, received_hash):
        raise HTTPException(status_code=401, detail="Invalid hash")

    return parsed


async def get_current_user(
    x_telegram_init_data: Optional[str] = Header(None),
) -> dict:
    if not x_telegram_init_data:
        raise HTTPException(status_code=401, detail="No auth data")
    data = verify_telegram_init_data(x_telegram_init_data)
    if "user" not in data:
        raise HTTPException(status_code=401, detail="User not found")
    return json.loads(data["user"])
