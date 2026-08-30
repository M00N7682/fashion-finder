"""
Musinsa (무신사) crawler.

Musinsa exposes public product listing APIs that return JSON.
Endpoint: https://api.musinsa.com/api2/dp/v1/plp/goods
Fallback: HTML scraping from https://www.musinsa.com/categories/item/
"""
from __future__ import annotations

import logging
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
        "002004": "무스탕/퍼", "002006": "코트", "002007": "롱패딩/다운",
        "002008": "숏패딩/다운", "002009": "패딩 베스트", "002012": "카디건",
        "002014": "사파리/헌팅 재킷", "002017": "나일론/코치 재킷", "002022": "블레이저",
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
        "004004": "토트백", "004005": "에코백", "004006": "보스턴/더플백",
    }},
}


class MusinsaCrawler(BaseCrawler):
    PLATFORM = "musinsa"
    BASE_URL = "https://www.musinsa.com"
    API_URL = "https://api.musinsa.com"

    CATEGORY_MAP = MUSINSA_CATEGORIES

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
                    logger.error("Musinsa crawl error (cat=%s, page=%d): %s", cat_id, page, e)
                    break

    async def _fetch_product_list(self, category_id: str, page: int) -> list[dict]:
        url = f"{self.API_URL}/api2/dp/v1/plp/goods"
        params = {
            "categoryCode": category_id,
            "page": page,
            "size": 60,
            "sort": "pop",
            "filter": "N",
        }
        headers = {
            "Referer": f"{self.BASE_URL}/categories/item/{category_id}",
            "Origin": self.BASE_URL,
        }

        try:
            data = await self._fetch_json(url, params=params, headers=headers)
            goods_list = data.get("data", {}).get("goodsList", [])
            if not goods_list:
                goods_list = data.get("data", {}).get("list", [])
            return goods_list
        except Exception:
            return await self._fetch_product_list_fallback(category_id, page)

    async def _fetch_product_list_fallback(self, category_id: str, page: int) -> list[dict]:
        """HTML scraping fallback if the API changes."""
        from bs4 import BeautifulSoup

        url = f"{self.BASE_URL}/categories/item/{category_id}"
        params = {"page": page, "sortCode": "pop"}

        try:
            resp = await self._fetch(url, params=params)
            soup = BeautifulSoup(resp.text, "lxml")
            items = []

            for card in soup.select("[class*='product-card'], [class*='li_inner']"):
                try:
                    link = card.select_one("a[href*='/products/']")
                    img = card.select_one("img")
                    name_el = card.select_one("[class*='product-name'], [class*='item_title']")
                    brand_el = card.select_one("[class*='brand'], [class*='item_title'] a")
                    price_el = card.select_one("[class*='price'], [class*='price_info']")

                    if not (link and img):
                        continue

                    href = link.get("href", "")
                    pid = href.rstrip("/").split("/")[-1]

                    price_text = price_el.get_text(strip=True) if price_el else "0"
                    price = int("".join(c for c in price_text if c.isdigit()) or "0")

                    items.append({
                        "goodsNo": pid,
                        "goodsName": name_el.get_text(strip=True) if name_el else "",
                        "brandName": brand_el.get_text(strip=True) if brand_el else "",
                        "price": price,
                        "normalPrice": price,
                        "imageUrl": img.get("src", "") or img.get("data-src", ""),
                    })
                except Exception:
                    continue

            return items

        except Exception as e:
            logger.warning("Musinsa HTML fallback failed for %s: %s", category_id, e)
            return []

    def _parse_product(self, raw: dict, category_id: str) -> ProductCreate | None:
        try:
            goods_no = str(raw.get("goodsNo") or raw.get("goodsId") or raw.get("id", ""))
            if not goods_no:
                return None

            name = raw.get("goodsName") or raw.get("name") or ""
            brand = raw.get("brandName") or raw.get("brand") or ""
            price = int(raw.get("price") or raw.get("salePrice") or 0)
            original_price = int(raw.get("normalPrice") or raw.get("originPrice") or price)
            discount_rate = 0.0
            if original_price and original_price > price:
                discount_rate = round((1 - price / original_price) * 100, 1)

            image_url = raw.get("imageUrl") or raw.get("thumbnailImageUrl") or ""
            if image_url and not image_url.startswith("http"):
                image_url = f"https://image.musinsa.com/images/goods_img/{image_url}"

            thumbnail = raw.get("thumbnailImageUrl") or image_url

            category_name = self._resolve_category(category_id)
            parent_cat = category_id[:3] if len(category_id) >= 3 else category_id

            return ProductCreate(
                platform="musinsa",
                platform_product_id=goods_no,
                name=name,
                brand=brand,
                price=price,
                original_price=original_price,
                discount_rate=discount_rate,
                category=self._map_parent_category(parent_cat),
                sub_category=category_name,
                image_url=image_url,
                thumbnail_url=thumbnail,
                product_url=f"{self.BASE_URL}/products/{goods_no}",
                rating=raw.get("rating"),
                review_count=raw.get("reviewCount"),
            )
        except Exception as e:
            logger.debug("Failed to parse musinsa product: %s", e)
            return None

    def _resolve_category(self, cat_id: str) -> str:
        for cat in self.CATEGORY_MAP.values():
            if cat_id in cat.get("sub", {}):
                return cat["sub"][cat_id]
        return ""

    def _map_parent_category(self, parent_id: str) -> str:
        mapping = {"001": "top", "002": "outer", "003": "bottom", "020": "dress", "005": "shoes", "004": "bag"}
        return mapping.get(parent_id, "other")
