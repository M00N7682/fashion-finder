"""
Crawl manager: orchestrates crawling, DB insertion, and embedding generation.
"""
from __future__ import annotations

import logging
from io import BytesIO

from PIL import Image
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.crawlers.ably import AblyCrawler
from app.crawlers.base import BaseCrawler
from app.crawlers.musinsa import MusinsaCrawler
from app.crawlers.twentynine_cm import TwentyNineCMCrawler
from app.embeddings.clip_engine import get_clip_engine
from app.embeddings.vector_store import get_vector_store
from app.models.database import async_session
from app.models.product import Product
from app.models.schemas import ProductCreate

logger = logging.getLogger(__name__)

CRAWLERS: dict[str, type[BaseCrawler]] = {
    "musinsa": MusinsaCrawler,
    "ably": AblyCrawler,
    "29cm": TwentyNineCMCrawler,
}


def get_crawler(platform: str) -> BaseCrawler:
    cls = CRAWLERS.get(platform)
    if cls is None:
        raise ValueError(f"Unknown platform: {platform}. Available: {list(CRAWLERS.keys())}")
    return cls()


async def crawl_and_store(
    platform: str,
    category: str | None = None,
    max_pages: int = 5,
    embed: bool = True,
) -> dict:
    """
    Full pipeline: crawl → store in DB → generate embeddings → store in vector DB.
    Returns stats dict.
    """
    crawler = get_crawler(platform)
    stats = {"platform": platform, "crawled": 0, "stored": 0, "embedded": 0, "errors": 0}

    try:
        async with async_session() as db:
            batch: list[Product] = []

            async for product_data in crawler.crawl_products(category=category, max_pages=max_pages):
                stats["crawled"] += 1

                existing = await db.execute(
                    select(Product).where(
                        Product.platform == product_data.platform,
                        Product.platform_product_id == product_data.platform_product_id,
                    )
                )
                existing_product = existing.scalar_one_or_none()

                if existing_product:
                    for field, value in product_data.model_dump(exclude_unset=True).items():
                        if value is not None:
                            setattr(existing_product, field, value)
                    batch.append(existing_product)
                else:
                    new_product = Product(**product_data.model_dump())
                    db.add(new_product)
                    batch.append(new_product)

                stats["stored"] += 1

                if len(batch) >= 50:
                    await db.commit()
                    if embed:
                        embedded = await _embed_products(batch, crawler)
                        stats["embedded"] += embedded
                    batch = []

            if batch:
                await db.commit()
                if embed:
                    embedded = await _embed_products(batch, crawler)
                    stats["embedded"] += embedded

    except Exception as e:
        logger.error("Crawl pipeline error for %s: %s", platform, e)
        stats["errors"] += 1
    finally:
        await crawler.close()

    logger.info("Crawl complete: %s", stats)
    return stats


async def _embed_products(products: list[Product], crawler: BaseCrawler) -> int:
    """Download images, generate CLIP embeddings, store in vector DB."""
    clip = get_clip_engine()
    store = get_vector_store()
    embedded_count = 0

    for product in products:
        if product.is_embedded:
            continue

        try:
            result = await crawler.download_image(product.image_url)
            if result is None:
                continue

            image_bytes, _ = result
            image = Image.open(BytesIO(image_bytes)).convert("RGB")
            embedding = clip.embed_image(image)

            store.upsert_single(
                id=product.id,
                embedding=embedding,
                metadata={
                    "platform": product.platform,
                    "platform_product_id": product.platform_product_id,
                    "name": product.name or "",
                    "brand": product.brand or "",
                    "price": product.price,
                    "category": product.category or "",
                    "product_url": product.product_url,
                    "image_url": product.image_url,
                },
            )

            product.embedding_id = product.id
            product.is_embedded = True
            embedded_count += 1

        except Exception as e:
            logger.warning("Failed to embed product %s: %s", product.id, e)

    async with async_session() as db:
        for p in products:
            if p.is_embedded:
                await db.merge(p)
        await db.commit()

    return embedded_count


async def get_crawl_stats() -> list[dict]:
    """Get crawl/embedding stats per platform."""
    async with async_session() as db:
        result = []
        for platform in CRAWLERS:
            total = await db.scalar(
                select(func.count(Product.id)).where(Product.platform == platform)
            )
            embedded = await db.scalar(
                select(func.count(Product.id)).where(
                    Product.platform == platform, Product.is_embedded == True
                )
            )
            last_crawl = await db.scalar(
                select(func.max(Product.crawled_at)).where(Product.platform == platform)
            )
            result.append({
                "platform": platform,
                "total_products": total or 0,
                "embedded_products": embedded or 0,
                "last_crawl": last_crawl,
            })
        return result
