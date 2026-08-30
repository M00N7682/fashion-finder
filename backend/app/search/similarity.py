"""
Production-grade similarity search engine.

Combines vector similarity search with metadata filtering
and cross-platform price comparison.
"""
from __future__ import annotations

import logging
import time
from io import BytesIO

import numpy as np
from PIL import Image
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.embeddings.clip_engine import get_clip_engine
from app.embeddings.vector_store import get_vector_store
from app.models.database import async_session
from app.models.product import Product
from app.models.schemas import (
    PriceComparison,
    PriceComparisonItem,
    SearchRequest,
    SearchResponse,
    SearchResult,
    ProductResponse,
)

logger = logging.getLogger(__name__)


class SimilaritySearchEngine:
    def __init__(self):
        self.clip = get_clip_engine()
        self.store = get_vector_store()

    async def search(
        self,
        image_bytes: bytes | None = None,
        request: SearchRequest | None = None,
    ) -> SearchResponse:
        start = time.time()

        if request is None:
            request = SearchRequest()

        query_embedding = self._build_query_embedding(image_bytes, request.text_query)

        where_filter = self._build_chroma_filter(request)

        results = self.store.query(
            query_embedding=query_embedding,
            n_results=min(request.top_k * 2, 200),
            where=where_filter,
        )

        product_ids = results["ids"][0] if results["ids"] else []
        distances = results["distances"][0] if results["distances"] else []

        if not product_ids:
            return SearchResponse(
                results=[],
                total=0,
                query_text=request.text_query,
                has_image=image_bytes is not None,
                processing_time_ms=round((time.time() - start) * 1000, 2),
            )

        async with async_session() as db:
            products_map = await self._fetch_products(db, product_ids)

        search_results = []
        for pid, dist in zip(product_ids, distances):
            product = products_map.get(pid)
            if product is None:
                continue

            similarity = 1.0 - dist
            if similarity < settings.SEARCH_SIMILARITY_THRESHOLD:
                continue

            if not self._passes_post_filter(product, request):
                continue

            search_results.append(SearchResult(
                product=ProductResponse.model_validate(product),
                similarity_score=round(similarity, 4),
                distance=round(dist, 4),
            ))

        search_results.sort(key=lambda r: r.similarity_score, reverse=True)
        search_results = search_results[: request.top_k]

        elapsed = round((time.time() - start) * 1000, 2)
        return SearchResponse(
            results=search_results,
            total=len(search_results),
            query_text=request.text_query,
            has_image=image_bytes is not None,
            processing_time_ms=elapsed,
        )

    def _build_query_embedding(
        self, image_bytes: bytes | None, text: str | None
    ) -> np.ndarray:
        image = None
        if image_bytes:
            image = Image.open(BytesIO(image_bytes)).convert("RGB")

        if image and text:
            return self.clip.embed_multimodal(image=image, text=text, image_weight=0.65, text_weight=0.35)
        elif image:
            return self.clip.embed_image(image)
        elif text:
            return self.clip.embed_text_with_prompts(text)
        else:
            raise ValueError("Either image or text query is required")

    def _build_chroma_filter(self, request: SearchRequest) -> dict | None:
        conditions = []

        if request.platforms:
            if len(request.platforms) == 1:
                conditions.append({"platform": request.platforms[0]})
            else:
                conditions.append({"$or": [{"platform": p} for p in request.platforms]})

        if request.category:
            conditions.append({"category": request.category})

        if not conditions:
            return None
        if len(conditions) == 1:
            return conditions[0]
        return {"$and": conditions}

    def _passes_post_filter(self, product: Product, request: SearchRequest) -> bool:
        if request.min_price is not None and product.price < request.min_price:
            return False
        if request.max_price is not None and product.price > request.max_price:
            return False
        if request.gender and product.gender and request.gender.lower() != product.gender.lower():
            return False
        if request.color and product.color:
            if request.color.lower() not in product.color.lower():
                return False
        if request.season and product.season:
            if request.season.lower() not in product.season.lower():
                return False
        return True

    async def _fetch_products(
        self, db: AsyncSession, product_ids: list[str]
    ) -> dict[str, Product]:
        result = await db.execute(
            select(Product).where(Product.id.in_(product_ids))
        )
        products = result.scalars().all()
        return {p.id: p for p in products}

    async def price_compare(
        self,
        image_bytes: bytes | None = None,
        text_query: str | None = None,
        top_k: int = 30,
    ) -> list[PriceComparison]:
        """
        Find similar products and group by visual similarity for price comparison.
        Uses a tighter similarity threshold to group "same" items across platforms.
        """
        request = SearchRequest(text_query=text_query, top_k=top_k)
        search_resp = await self.search(image_bytes=image_bytes, request=request)

        if not search_resp.results:
            return []

        groups: dict[str, list[SearchResult]] = {}
        for r in search_resp.results:
            key = self._grouping_key(r)
            if key not in groups:
                groups[key] = []
            groups[key].append(r)

        comparisons = []
        for key, items in groups.items():
            if not items:
                continue

            prices = [i.product.price for i in items if i.product.price > 0]
            if not prices:
                continue

            comp_items = [
                PriceComparisonItem(
                    platform=i.product.platform,
                    product_id=i.product.id,
                    name=i.product.name,
                    price=i.product.price,
                    original_price=i.product.original_price,
                    discount_rate=i.product.discount_rate,
                    product_url=i.product.product_url,
                    image_url=i.product.image_url,
                    similarity_score=i.similarity_score,
                )
                for i in sorted(items, key=lambda x: x.product.price)
            ]

            representative = items[0].product
            comparisons.append(PriceComparison(
                product_name=representative.name,
                brand=representative.brand,
                category=representative.category,
                items=comp_items,
                lowest_price=min(prices),
                highest_price=max(prices),
                average_price=round(sum(prices) / len(prices), 0),
            ))

        comparisons.sort(key=lambda c: c.lowest_price)
        return comparisons

    def _grouping_key(self, result: SearchResult) -> str:
        """Group products by category + brand for price comparison."""
        cat = result.product.category or "unknown"
        brand = (result.product.brand or "unknown").lower().strip()
        score_bucket = int(result.similarity_score * 10)
        return f"{cat}_{brand}_{score_bucket}"


_engine: SimilaritySearchEngine | None = None


def get_search_engine() -> SimilaritySearchEngine:
    global _engine
    if _engine is None:
        _engine = SimilaritySearchEngine()
    return _engine
