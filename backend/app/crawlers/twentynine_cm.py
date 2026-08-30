"""
29CM crawler.

29CM provides public product data through their web API.
Endpoint: https://search-api.29cm.co.kr/api/v4/search/products
"""
from __future__ import annotations

import logging
from typing import AsyncIterator

from app.config import settings
from app.crawlers.base import BaseCrawler
from app.models.schemas import ProductCreate

logger = logging.getLogger(__name__)

TWENTYNINE_CATEGORIES = {
    "top": {"id": "268100100", "name": "상의", "sub": {
        "268100101": "티셔츠", "268100102": "셔츠/블라우스", "268100103": "니트/스웨터",
        "268100104": "맨투맨/후드", "268100105": "슬리브리스",
    }},
    "outer": {"id": "268100200", "name": "아우터", "sub": {
        "268100201": "자켓/블레이저", "268100202": "코트", "268100203": "점퍼/패딩",
        "268100204": "가디건", "268100205": "베스트",
    }},
    "bottom": {"id": "268100300", "name": "하의", "sub": {
        "268100301": "팬츠", "268100302": "데님", "268100303": "숏팬츠",
        "268100304": "스커트", "268100305": "레깅스",
    }},
    "dress": {"id": "268100400", "name": "원피스/세트", "sub": {
        "268100401": "원피스", "268100402": "점프수트", "268100403": "투피스/세트",
    }},
    "shoes": {"id": "272100100", "name": "신발", "sub": {
        "272100101": "스니커즈", "272100102": "로퍼/플랫", "272100103": "샌들/슬리퍼",
        "272100104": "부츠", "272100105": "힐/펌프스",
    }},
    "bag": {"id": "273100100", "name": "가방", "sub": {
        "273100101": "숄더/토트백", "273100102": "크로스백", "273100103": "백팩",
        "273100104": "클러치/파우치",
    }},
}


class TwentyNineCMCrawler(BaseCrawler):
    PLATFORM = "29cm"
    BASE_URL = "https://www.29cm.co.kr"
    API_URL = "https://search-api.29cm.co.kr"

    CATEGORY_MAP = TWENTYNINE_CATEGORIES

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
            page = 0
            while page < max_pages:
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
                    logger.error("29CM crawl error (cat=%s, page=%d): %s", cat_id, page, e)
                    break

    async def _fetch_product_list(self, category_id: str, page: int) -> list[dict]:
        url = f"{self.API_URL}/api/v4/search/products"
        params = {
            "categoryLargeCode": category_id[:9] if len(category_id) > 9 else category_id,
            "categoryMediumCode": category_id,
            "page": page,
            "limit": 60,
            "sort": "RECOMMEND",
        }
        headers = {
            "Referer": self.BASE_URL,
            "Origin": self.BASE_URL,
        }

        try:
            data = await self._fetch_json(url, params=params, headers=headers)
            products = (
                data.get("data", {}).get("products", [])
                or data.get("products", [])
                or data.get("items", [])
            )
            return products
        except Exception:
            return await self._fetch_html_fallback(category_id, page)

    async def _fetch_html_fallback(self, category_id: str, page: int) -> list[dict]:
        from bs4 import BeautifulSoup

        url = f"{self.BASE_URL}/category/{category_id}"
        try:
            resp = await self._fetch(url, params={"page": page + 1})
            soup = BeautifulSoup(resp.text, "lxml")
            items = []

            for card in soup.select("[class*='product'], [class*='item-card']"):
                try:
                    link = card.select_one("a[href*='/products/']")
                    img = card.select_one("img")
                    name_el = card.select_one("[class*='name'], [class*='title']")
                    brand_el = card.select_one("[class*='brand']")
                    price_el = card.select_one("[class*='sale-price'], [class*='price']")

                    if not (link and img):
                        continue

                    href = link.get("href", "")
                    pid = "".join(c for c in href.split("/")[-1] if c.isdigit())

                    price_text = price_el.get_text(strip=True) if price_el else "0"
                    price = int("".join(c for c in price_text if c.isdigit()) or "0")

                    items.append({
                        "itemNo": pid,
                        "itemName": name_el.get_text(strip=True) if name_el else "",
                        "brandName": brand_el.get_text(strip=True) if brand_el else "",
                        "salePrice": price,
                        "consumerPrice": price,
                        "imageUrl": img.get("src", "") or img.get("data-src", ""),
                    })
                except Exception:
                    continue
            return items

        except Exception as e:
            logger.warning("29CM HTML fallback failed: %s", e)
            return []

    def _parse_product(self, raw: dict, category_id: str) -> ProductCreate | None:
        try:
            item_no = str(
                raw.get("itemNo")
                or raw.get("item_no")
                or raw.get("productNo")
                or raw.get("id")
                or ""
            )
            if not item_no:
                return None

            name = raw.get("itemName") or raw.get("item_name") or raw.get("name") or ""
            brand = raw.get("brandName") or raw.get("brand_name") or raw.get("brand") or ""
            price = int(raw.get("salePrice") or raw.get("sale_price") or raw.get("price") or 0)
            original_price = int(raw.get("consumerPrice") or raw.get("consumer_price") or raw.get("original_price") or price)

            discount_rate = 0.0
            if original_price and original_price > price:
                discount_rate = round((1 - price / original_price) * 100, 1)

            image_url = raw.get("imageUrl") or raw.get("image_url") or raw.get("thumbnail") or ""
            if image_url and not image_url.startswith("http"):
                image_url = f"https:{image_url}" if image_url.startswith("//") else f"https://img.29cm.co.kr/{image_url}"

            parent_cat = self._find_parent_category(category_id)

            return ProductCreate(
                platform="29cm",
                platform_product_id=item_no,
                name=name,
                brand=brand,
                price=price,
                original_price=original_price,
                discount_rate=discount_rate,
                category=parent_cat,
                sub_category=self._resolve_sub_category(category_id),
                image_url=image_url,
                thumbnail_url=image_url,
                product_url=f"{self.BASE_URL}/products/{item_no}",
                rating=raw.get("rating") or raw.get("reviewScore"),
                review_count=raw.get("reviewCount") or raw.get("review_count"),
            )
        except Exception as e:
            logger.debug("Failed to parse 29CM product: %s", e)
            return None

    def _find_parent_category(self, cat_id: str) -> str:
        for key, val in self.CATEGORY_MAP.items():
            if cat_id in val.get("sub", {}):
                return key
        return "other"

    def _resolve_sub_category(self, cat_id: str) -> str:
        for val in self.CATEGORY_MAP.values():
            if cat_id in val.get("sub", {}):
                return val["sub"][cat_id]
        return ""
