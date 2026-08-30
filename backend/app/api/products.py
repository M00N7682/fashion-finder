from __future__ import annotations

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.models.product import Product
from app.models.schemas import ProductResponse

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=list[ProductResponse])
async def list_products(
    platform: str | None = Query(None),
    category: str | None = Query(None),
    brand: str | None = Query(None),
    min_price: int | None = Query(None, ge=0),
    max_price: int | None = Query(None, ge=0),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Product)

    if platform:
        query = query.where(Product.platform == platform)
    if category:
        query = query.where(Product.category == category)
    if brand:
        query = query.where(Product.brand.ilike(f"%{brand}%"))
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)

    query = query.offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    products = result.scalars().all()

    return [ProductResponse.model_validate(p) for p in products]


@router.get("/stats")
async def product_stats(db: AsyncSession = Depends(get_db)):
    total = await db.scalar(select(func.count(Product.id)))
    embedded = await db.scalar(
        select(func.count(Product.id)).where(Product.is_embedded == True)
    )

    platform_counts = {}
    for platform in ["musinsa", "ably", "29cm"]:
        count = await db.scalar(
            select(func.count(Product.id)).where(Product.platform == platform)
        )
        platform_counts[platform] = count or 0

    category_counts = {}
    cat_rows = await db.execute(
        select(Product.category, func.count(Product.id))
        .group_by(Product.category)
    )
    for cat, count in cat_rows:
        if cat:
            category_counts[cat] = count

    return {
        "total_products": total or 0,
        "total_embedded": embedded or 0,
        "by_platform": platform_counts,
        "by_category": category_counts,
    }


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(404, "상품을 찾을 수 없습니다.")
    return ProductResponse.model_validate(product)
