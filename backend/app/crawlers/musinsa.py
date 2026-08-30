"""
Musinsa (무신사) crawler.

Musinsa uses Next.js SSR and embeds product data in __NEXT_DATA__.
Path: __NEXT_DATA__.props.pageProps.dehydratedState.queries[*].state.data.pages[*].data.list
"""
from __future__ import annotations

import json
import logging
import re
from typing import AsyncIterator

from app.config import settings
from app.crawlers.base import BaseCrawler
from app.models.schemas import ProductCreate

logger = logging.getLogger(__name__)

MUSINSA_CATEGORIES = {
    "top": {"id": "001", "name": "상의", "sub": {
        "001001": "반소매 티셔츠", "001002": "긴소매 티셔츠", "001003": "셔츠/블라우스",
        "001004": "피케/카라 티셔츠", "001005": "맨투맨/스웨트셔츠", "001006": "니트/스웨터",
        "001010": "민소매 티셔츠", "001011": "후드 티셔츠",
    }},
    "outer": {"id": "002", "name": "아우터", "sub": {
        "002001": "후드 집업", "002002": "블루종/MA-1", "002003": "레더/라이더스 재킷",
        "002006": "코트", "002007": "롱패딩/다운", "002008": "숏패딩/다운",
        "002012": "카디건", "002017": "나일론/코치 재킷", "002022": "블레이저",
    }},
    "bottom": {"id": "003", "name": "바지", "sub": {
        "003002": "데님 팬츠", "003004": "코튼 팬츠", "003005": "슈트 팬츠/슬랙스",
        "003007": "트레이닝/조거 팬츠", "003008": "숏 팬츠", "003009": "레깅스",
    }},
    "dress": {"id": "020", "name": "원피스/스커트", "sub": {
        "020001": "미니 원피스", "020002": "미디 원피스", "020003": "맥시 원피스",
        "020008": "미니스커트", "020009": "미디스커트", "020010": "롱스커트",
    }},
    "shoes": {"id": "005", "name": "신발", "sub": {
        "005014": "스니커즈", "005002": "구두", "005006": "샌들",
        "005003": "부츠", "005015": "슬리퍼",
    }},
    "bag": {"id": "004", "name": "가방", "sub": {
        "004001": "백팩", "004002": "메신저/크로스백", "004003": "숄더백",
        "004004": "토트백", "004005": "에코백",
    }},
}

CAT_MAPPING = {"001": "top", "002": "outer", "003": "bottom", "020": "dress", "005": "shoes", "004": "bag"}


class MusinsaCrawler(BaseCrawler):
    PLATFORM = "musinsa"
    BASE_URL = "https://www.musinsa.com"
    CATEGORY_MAP = MUSINSA_CATEGORIES

    async def get_categories(self) -> list[dict]:
        return [
            {
                "id": val["id"], "name": val["name"], "key": key,
                "sub_categories": [{"id": k, "name": v} for k, v in val.get("sub", {}).items()],
            }
            for key, val in self.CATEGORY_MAP.items()
        ]

    async def crawl_products(
        self, category: str | None = None, max_pages: int | None = None,
    ) -> AsyncIterator[ProductCreate]:
        max_pages = max_pages or settings.CRAWL_MAX_PAGES

        cat_ids = []
        if category and category in self.CATEGORY_MAP:
            cat_ids = list(self.CATEGORY_MAP[category].get("sub", {}).keys())
        else:
            for cat in self.CATEGORY_MAP.values():
                cat_ids.extend(cat.get("sub", {}).keys())

        for cat_id in cat_ids:
            page = 1
            while page <= max_pages:
                try:
                    products = await self._fetch_from_next_data(cat_id, page)
                    if not products:
                        break
                    for p in products:
                        yield p
                    logger.info("Musinsa cat=%s page=%d: %d products", cat_id, page, len(products))
                    page += 1
                except Exception as e:
                    logger.error("Musinsa crawl error (cat=%s page=%d): %s", cat_id, page, e)
                    break

    async def _fetch_from_next_data(self, category_id: str, page: int) -> list[ProductCreate]:
        url = f"{self.BASE_URL}/category/{category_id}/goods"
        params = {"page": page, "gf": "A"}
        resp = await self._fetch(url, params=params)

        match = re.search(
            r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',
            resp.text,
            re.DOTALL,
        )
        if not match:
            logger.warning("No __NEXT_DATA__ found for cat=%s page=%d", category_id, page)
            return []

        try:
            next_data = json.loads(match.group(1))
        except json.JSONDecodeError:
            logger.warning("Failed to parse __NEXT_DATA__ JSON for cat=%s", category_id)
            return []

        goods_list = self._extract_goods_list(next_data)
        if not goods_list:
            return []

        products = []
        seen = set()
        parent_cat = category_id[:3]

        for raw in goods_list:
            try:
                goods_no = str(raw.get("goodsNo", ""))
                if not goods_no or goods_no in seen:
                    continue
                seen.add(goods_no)

                name = raw.get("goodsName", "")
                if not name:
                    continue

                price = int(raw.get("price") or raw.get("salePrice") or 0)
                normal_price = int(raw.get("normalPrice") or raw.get("originPrice") or price)
                sale_rate = raw.get("saleRate") or raw.get("discountRate") or 0
                if isinstance(sale_rate, str):
                    sale_rate = float(sale_rate.replace("%", "")) if sale_rate else 0

                if normal_price > price and sale_rate == 0:
                    sale_rate = round((1 - price / normal_price) * 100, 1)

                thumbnail = raw.get("thumbnail") or raw.get("thumbnailImageUrl") or raw.get("imageUrl") or ""

                brand = raw.get("brandName") or raw.get("brand") or ""
                gender = raw.get("displayGenderText") or ""

                rating = raw.get("averageReviewScore") or raw.get("rating")
                review_count = raw.get("reviewCount") or raw.get("totalReviewCount")

                products.append(ProductCreate(
                    platform="musinsa",
                    platform_product_id=goods_no,
                    name=name,
                    brand=brand,
                    price=price,
                    original_price=normal_price,
                    discount_rate=float(sale_rate),
                    category=CAT_MAPPING.get(parent_cat, "other"),
                    sub_category=self._resolve_category(category_id),
                    gender=gender,
                    image_url=thumbnail,
                    thumbnail_url=thumbnail,
                    product_url=raw.get("goodsLinkUrl") or f"{self.BASE_URL}/products/{goods_no}",
                    rating=float(rating) if rating else None,
                    review_count=int(review_count) if review_count else None,
                ))
            except Exception as e:
                logger.debug("Failed to parse musinsa product: %s", e)

        return products

    def _extract_goods_list(self, next_data: dict) -> list[dict]:
        """Navigate the __NEXT_DATA__ structure to find the product list."""
        try:
            queries = (
                next_data.get("props", {})
                .get("pageProps", {})
                .get("dehydratedState", {})
                .get("queries", [])
            )

            for query in queries:
                state_data = query.get("state", {}).get("data", {})

                if isinstance(state_data, dict) and "pages" in state_data:
                    for page_data in state_data["pages"]:
                        if isinstance(page_data, dict):
                            inner = page_data.get("data", {})
                            if isinstance(inner, dict) and "list" in inner:
                                goods = inner["list"]
                                if goods and isinstance(goods, list) and isinstance(goods[0], dict):
                                    if "goodsNo" in goods[0] or "goodsName" in goods[0]:
                                        return goods

                if isinstance(state_data, dict) and "list" in state_data:
                    goods = state_data["list"]
                    if goods and isinstance(goods, list):
                        return goods

        except Exception as e:
            logger.debug("Error extracting goods list: %s", e)

        return []

    def _resolve_category(self, cat_id: str) -> str:
        for cat in self.CATEGORY_MAP.values():
            if cat_id in cat.get("sub", {}):
                return cat["sub"][cat_id]
        return ""
