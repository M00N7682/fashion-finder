from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl


class ProductBase(BaseModel):
    platform: str
    platform_product_id: str
    name: str
    brand: str | None = None
    price: int
    original_price: int | None = None
    discount_rate: float | None = 0.0
    currency: str = "KRW"
    category: str | None = None
    sub_category: str | None = None
    color: str | None = None
    season: str | None = None
    gender: str | None = None
    image_url: str
    thumbnail_url: str | None = None
    product_url: str
    description: str | None = None
    rating: float | None = None
    review_count: int | None = 0


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: str
    is_embedded: bool = False
    crawled_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SearchResult(BaseModel):
    product: ProductResponse
    similarity_score: float = Field(ge=0.0, le=1.0)
    distance: float


class SearchRequest(BaseModel):
    text_query: str | None = Field(None, max_length=500, description="텍스트 검색어 (예: 검정색 블라우스 여름용)")
    platforms: list[str] | None = Field(None, description="검색할 플랫폼 필터")
    category: str | None = None
    min_price: int | None = Field(None, ge=0)
    max_price: int | None = Field(None, ge=0)
    gender: str | None = None
    color: str | None = None
    season: str | None = None
    top_k: int = Field(default=30, ge=1, le=100)


class SearchResponse(BaseModel):
    results: list[SearchResult]
    total: int
    query_text: str | None = None
    has_image: bool = False
    processing_time_ms: float


class PriceComparison(BaseModel):
    product_name: str
    brand: str | None
    category: str | None
    items: list[PriceComparisonItem]
    lowest_price: int
    highest_price: int
    average_price: float


class PriceComparisonItem(BaseModel):
    platform: str
    product_id: str
    name: str
    price: int
    original_price: int | None
    discount_rate: float | None
    product_url: str
    image_url: str
    similarity_score: float


class CrawlStatusResponse(BaseModel):
    platform: str
    status: str
    total_products: int
    embedded_products: int
    last_crawl: datetime | None
    message: str | None = None


class HealthResponse(BaseModel):
    status: str
    version: str
    model_loaded: bool
    total_products: int
    total_embedded: int
