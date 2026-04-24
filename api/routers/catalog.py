from fastapi import APIRouter, HTTPException, Request, Depends
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "bot"))

from db.database import (
    get_categories as db_categories,
    get_products as db_products,
    get_product as db_product,
    search_products as db_search,
    count_products_in_category,
)

router = APIRouter(prefix="/api/catalog", tags=["catalog"])
limiter = Limiter(key_func=get_remote_address)


@router.get("/categories")
@limiter.limit("60/minute")
async def get_categories(request: Request):
    categories = await db_categories(active_only=True)
    for cat in categories:
        cat["product_count"] = await count_products_in_category(cat["id"])
    return categories


@router.get("/categories/{category_id}/products")
@limiter.limit("60/minute")
async def get_category_products(request: Request, category_id: int):
    if category_id < 1:
        raise HTTPException(400, "Invalid category_id")
    return await db_products(category_id=category_id, active_only=True)


@router.get("/products")
@limiter.limit("60/minute")
async def get_products(
    request: Request,
    category_id: Optional[int] = None,
    limit: int = 50,
    offset: int = 0,
):
    return await db_products(
        category_id=category_id, active_only=True, limit=min(limit, 200), offset=offset
    )


@router.get("/products/search")
@limiter.limit("30/minute")
async def search(request: Request, q: str = ""):
    if len(q) < 2:
        raise HTTPException(400, "Query too short")
    return await db_search(q, limit=20)


@router.get("/products/{product_id}")
@limiter.limit("60/minute")
async def get_product(request: Request, product_id: int):
    if product_id < 1:
        raise HTTPException(400, "Invalid product_id")
    product = await db_product(product_id)
    if not product or not product.get("active"):
        raise HTTPException(404, "Product not found")
    return product
