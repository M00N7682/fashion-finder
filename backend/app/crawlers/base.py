"""
Base crawler with rate limiting, retry, and image download.
All platform-specific crawlers inherit from this.
"""
from __future__ import annotations

import asyncio
import hashlib
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import AsyncIterator

import httpx
from PIL import Image
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.models.schemas import ProductCreate

logger = logging.getLogger(__name__)


class BaseCrawler(ABC):
    PLATFORM: str = ""

    def __init__(self):
        self._client: httpx.AsyncClient | None = None
        self._semaphore = asyncio.Semaphore(3)
        self._request_count = 0

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(30.0),
                follow_redirects=True,
                headers={
                    "User-Agent": settings.CRAWL_USER_AGENT,
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
                    "Accept-Encoding": "gzip, deflate, br",
                },
            )
        return self._client

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
    async def _fetch(self, url: str, **kwargs) -> httpx.Response:
        async with self._semaphore:
            await asyncio.sleep(settings.CRAWL_RATE_LIMIT)
            client = await self._get_client()
            resp = await client.get(url, **kwargs)
            resp.raise_for_status()
            self._request_count += 1
            return resp

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
    async def _fetch_json(self, url: str, **kwargs) -> dict:
        async with self._semaphore:
            await asyncio.sleep(settings.CRAWL_RATE_LIMIT)
            client = await self._get_client()
            resp = await client.get(url, **kwargs)
            resp.raise_for_status()
            self._request_count += 1
            return resp.json()

    async def download_image(self, url: str) -> tuple[bytes, Path] | None:
        try:
            url_hash = hashlib.md5(url.encode()).hexdigest()
            ext = Path(url.split("?")[0]).suffix or ".jpg"
            local_path = settings.IMAGE_CACHE_DIR / f"{self.PLATFORM}_{url_hash}{ext}"

            if local_path.exists():
                return local_path.read_bytes(), local_path

            client = await self._get_client()
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.content

            local_path.write_bytes(data)
            return data, local_path

        except Exception as e:
            logger.warning("Failed to download image %s: %s", url, e)
            return None

    @abstractmethod
    async def crawl_products(
        self, category: str | None = None, max_pages: int | None = None
    ) -> AsyncIterator[ProductCreate]:
        """Yield products from the platform."""
        ...

    @abstractmethod
    async def get_categories(self) -> list[dict]:
        """Return available categories for the platform."""
        ...
