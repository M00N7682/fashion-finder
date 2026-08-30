"""
Musinsa (무신사) crawler.

Musinsa serves SSR HTML with product data directly in the DOM.
URL pattern: https://www.musinsa.com/category/{catCode}/goods?gf=A
"""
from __future__ import annotations

import logging
import re
from typing import AsyncIterator

from bs4 import BeautifulSoup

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


class MusinsaCrawler(BaseCrawler):
    PLATFORM = "musinsa"
    BASE_URL = "https://www.musinsa.com"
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
                    products = await self._scrape_page(cat_id, page)
                    if not products:
                        break
                    for p in products:
                        yield p
                    logger.info("Musinsa cat=%s page=%d: %d products", cat_id, page, len(products))
                    page += 1
                except Exception as e:
                    logger.error("Musinsa crawl error (cat=%s, page=%d): %s", cat_id, page, e)
                    break

    async def _scrape_page(self, category_id: str, page: int) -> list[ProductCreate]:
        url = f"{self.BASE_URL}/category/{category_id}/goods"
        params = {"page": page, "gf": "A"}
        resp = await self._fetch(url, params=params)
        soup = BeautifulSoup(resp.text, "lxml")

        products = []

        for link_el in soup.select("a[href*='/products/']"):
            try:
                href = link_el.get("href", "")
                pid_match = re.search(r"/products/(\d+)", href)
                if not pid_match:
                    continue
                pid = pid_match.group(1)

                card = link_el
                while card and card.name != "div":
                    card = card.parent
                if not card:
                    card = link_el.parent

                img = link_el.select_one("img") or (card.select_one("img") if card else None)
                image_url = ""
                if img:
                    image_url = img.get("src", "") or img.get("data-src", "") or img.get("data-original", "")
                    if image_url.startswith("//"):
                        image_url = f"https:{image_url}"

                text_content = link_el.get_text(separator="|", strip=True) if link_el else ""
                parent_text = card.get_text(separator="|", strip=True) if card else text_content

                brand = ""
                name = ""
                price = 0
                original_price = 0
                discount_rate = 0.0
                rating = None
                review_count = None

                parts = [p.strip() for p in parent_text.split("|") if p.strip()]

                price_pattern = re.compile(r"([\d,]+)원")
                discount_pattern = re.compile(r"(\d+)%")
                rating_pattern = re.compile(r"(\d\.\d)\((\d[\d,]*)\)")

                name_parts = []
                for part in parts:
                    price_m = price_pattern.search(part)
                    disc_m = discount_pattern.search(part)
                    rate_m = rating_pattern.search(part)

                    if rate_m:
                        rating = float(rate_m.group(1))
                        review_text = rate_m.group(2).replace(",", "").replace("천", "000").replace("+", "")
                        review_count = int(re.sub(r"[^\d]", "", review_text) or "0")
                    elif price_m and not disc_m:
                        p_val = int(price_m.group(1).replace(",", ""))
                        if price == 0:
                            price = p_val
                        elif p_val != price:
                            original_price = max(price, p_val)
                            price = min(price, p_val)
                    elif disc_m and price_pattern.search(part):
                        disc_val = int(disc_m.group(1))
                        p_val = int(price_pattern.search(part).group(1).replace(",", ""))
                        discount_rate = float(disc_val)
                        price = p_val
                    elif disc_m and not price_m:
                        discount_rate = float(disc_m.group(1))
                    elif part in ("옵션", "남성", "여성", "공용", "옵션비 별도"):
                        continue
                    elif not name:
                        if len(part) > 2 and not part.isdigit():
                            name = part
                    elif not brand and len(part) > 1 and part != name:
                        pass

                if not name:
                    name_candidates = [p for p in parts if len(p) > 5 and not price_pattern.search(p) and not rating_pattern.search(p)]
                    if name_candidates:
                        name = name_candidates[0]

                if not name or not pid:
                    continue

                brand_el = card.select_one("[class*='brand']") if card else None
                if brand_el:
                    brand = brand_el.get_text(strip=True)
                else:
                    for p in parts:
                        if len(p) > 1 and p != name and not price_pattern.search(p) and not rating_pattern.search(p) and p not in ("옵션", "남성", "여성", "공용", "옵션비 별도"):
                            brand = p
                            break

                if original_price == 0 and discount_rate > 0 and price > 0:
                    original_price = int(price / (1 - discount_rate / 100))
                if original_price > 0 and discount_rate == 0 and original_price > price:
                    discount_rate = round((1 - price / original_price) * 100, 1)

                parent_cat = category_id[:3] if len(category_id) >= 3 else category_id
                cat_mapping = {"001": "top", "002": "outer", "003": "bottom", "020": "dress", "005": "shoes", "004": "bag"}

                products.append(ProductCreate(
                    platform="musinsa",
                    platform_product_id=pid,
                    name=name,
                    brand=brand,
                    price=price,
                    original_price=original_price or price,
                    discount_rate=discount_rate,
                    category=cat_mapping.get(parent_cat, "other"),
                    sub_category=self._resolve_category(category_id),
                    image_url=image_url,
                    thumbnail_url=image_url,
                    product_url=f"{self.BASE_URL}/products/{pid}",
                    rating=rating,
                    review_count=review_count,
                ))

            except Exception as e:
                logger.debug("Failed to parse musinsa product element: %s", e)
                continue

        seen = set()
        unique = []
        for p in products:
            if p.platform_product_id not in seen:
                seen.add(p.platform_product_id)
                unique.append(p)
        return unique

    def _resolve_category(self, cat_id: str) -> str:
        for cat in self.CATEGORY_MAP.values():
            if cat_id in cat.get("sub", {}):
                return cat["sub"][cat_id]
        return ""
