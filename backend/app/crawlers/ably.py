"""
Ably (에이블리) crawler.

Ably's web version exposes product data through their public API.
Endpoint: https://api.a-bly.com/api/v2/goods/
"""
from __future__ import annotations

import logging
from typing import AsyncIterator

from app.config import settings
from app.crawlers.base import BaseCrawler
from app.models.schemas import ProductCreate

logger = logging.getLogger(__name__)

ABLY_CATEGORIES = {
    "top": {"id": 1, "name": "상의", "sub": {
        100: "티셔츠", 101: "블라우스/셔츠", 102: "니트/스웨터",
        103: "맨투맨/후드", 104: "베스트/조끼",
    }},
    "bottom": {"id": 2, "name": "하의", "sub": {
        200: "청바지", 201: "슬랙스", 202: "반바지",
        203: "레깅스", 204: "트레이닝",
    }},
    "outer": {"id": 3, "name": "아우터", "sub": {
        300: "자켓", 301: "가디건", 302: "코트",
        303: "패딩", 304: "점퍼",
    }},
    "dress": {"id": 4, "name": "원피스", "sub": {
        400: "미니원피스", 401: "미디원피스", 402: "맥시원피스",
        403: "투피스/세트",
    }},
    "shoes": {"id": 7, "name": "신발", "sub": {
        700: "스니커즈", 701: "구두/로퍼", 702: "샌들/슬리퍼",
        703: "부츠",
    }},
    "bag": {"id": 8, "name": "가방", "sub": {
        800: "숄더백", 801: "크로스백", 802: "백팩",
        803: "토트백", 804: "클러치/파우치",
    }},
}


class AblyCrawler(BaseCrawler):
    PLATFORM = "ably"
    BASE_URL = "https://m.a-bly.com"
    API_URL = "https://api.a-bly.com"

    CATEGORY_MAP = ABLY_CATEGORIES

    async def get_categories(self) -> list[dict]:
        result = []
        for key, val in self.CATEGORY_MAP.items():
            result.append({
                "id": val["id"],
                "name": val["name"],
                "key": key,
                "sub_categories": [
                    {"id": k, "name": v} for k, v in val.get("sub", {}).items()
                ],
            })
        return result

    async def crawl_products(
        self,
        category: str | None = None,
        max_pages: int | None = None,
    ) -> AsyncIterator[ProductCreate]:
        max_pages = max_pages or settings.CRAWL_MAX_PAGES

        cat_ids = []
        if category and category in self.CATEGORY_MAP:
            sub = self.CATEGORY_MAP[category].get("sub", {})
            cat_ids = list(sub.keys())
        else:
            for cat in self.CATEGORY_MAP.values():
                cat_ids.extend(cat.get("sub", {}).keys())

        for cat_id in cat_ids:
            page = 1
            while page <= max_pages:
                try:
                    products = await self._fetch_product_list(cat_id, page)
                    if not products:
                        break

                    for raw in products:
                        product = self._parse_product(raw, cat_id)
                        if product:
                            yield product

                    page += 1

                except Exception as e:
                    logger.error("Ably crawl error (cat=%s, page=%d): %s", cat_id, page, e)
                    break

    async def _fetch_product_list(self, category_id: int, page: int) -> list[dict]:
        url = f"{self.API_URL}/api/v2/goods/"
        params = {
            "category": category_id,
            "page": page,
            "size": 50,
            "sort": "recommend",
        }
        headers = {
            "Referer": self.BASE_URL,
            "Origin": self.BASE_URL,
            "X-Requested-With": "XMLHttpRequest",
        }

        try:
            data = await self._fetch_json(url, params=params, headers=headers)
            return data.get("goods", []) or data.get("results", []) or data.get("data", {}).get("goods", [])
        except Exception as e:
            logger.warning("Ably API failed for cat %s page %d: %s", category_id, page, e)
            return await self._fetch_html_fallback(category_id, page)

    async def _fetch_html_fallback(self, category_id: int, page: int) -> list[dict]:
        from bs4 import BeautifulSoup

        url = f"{self.BASE_URL}/goods/category/{category_id}"
        try:
            resp = await self._fetch(url, params={"page": page})
            soup = BeautifulSoup(resp.text, "lxml")
            items = []

            for card in soup.select("[class*='goods'], [class*='product']"):
                try:
                    link = card.select_one("a[href*='/goods/']")
                    img = card.select_one("img")
                    name_el = card.select_one("[class*='name'], [class*='title']")
                    price_el = card.select_one("[class*='price']")

                    if not (link and img):
                        continue

                    href = link.get("href", "")
                    gid = "".join(c for c in href.split("/")[-1] if c.isdigit())

                    price_text = price_el.get_text(strip=True) if price_el else "0"
                    price = int("".join(c for c in price_text if c.isdigit()) or "0")

                    items.append({
                        "goods_sno": gid,
                        "goods_name": name_el.get_text(strip=True) if name_el else "",
                        "sell_price": price,
                        "origin_price": price,
                        "image_url": img.get("src", "") or img.get("data-src", ""),
                    })
                except Exception:
                    continue
            return items

        except Exception as e:
            logger.warning("Ably HTML fallback failed: %s", e)
            return []

    def _parse_product(self, raw: dict, category_id: int) -> ProductCreate | None:
        try:
            gid = str(
                raw.get("goods_sno")
                or raw.get("goods_id")
                or raw.get("id")
                or ""
            )
            if not gid:
                return None

            name = raw.get("goods_name") or raw.get("name") or ""
            brand = raw.get("market_name") or raw.get("brand") or raw.get("shop_name") or ""
            price = int(raw.get("sell_price") or raw.get("price") or 0)
            original_price = int(raw.get("origin_price") or raw.get("original_price") or price)

            discount_rate = 0.0
            if original_price and original_price > price:
                discount_rate = round((1 - price / original_price) * 100, 1)

            image_url = raw.get("image_url") or raw.get("first_image") or raw.get("thumbnail") or ""
            if image_url and not image_url.startswith("http"):
                image_url = f"https:{image_url}" if image_url.startswith("//") else f"https://image.a-bly.com/{image_url}"

            parent_cat = self._find_parent_category(category_id)

            return ProductCreate(
                platform="ably",
                platform_product_id=gid,
                name=name,
                brand=brand,
                price=price,
                original_price=original_price,
                discount_rate=discount_rate,
                category=parent_cat,
                sub_category=self._resolve_sub_category(category_id),
                image_url=image_url,
                thumbnail_url=image_url,
                product_url=f"{self.BASE_URL}/goods/{gid}",
                rating=raw.get("rating"),
                review_count=raw.get("review_count"),
            )
        except Exception as e:
            logger.debug("Failed to parse ably product: %s", e)
            return None

    def _find_parent_category(self, cat_id: int) -> str:
        for key, val in self.CATEGORY_MAP.items():
            if cat_id in val.get("sub", {}):
                return key
        return "other"

    def _resolve_sub_category(self, cat_id: int) -> str:
        for val in self.CATEGORY_MAP.values():
            if cat_id in val.get("sub", {}):
                return val["sub"][cat_id]
        return ""
