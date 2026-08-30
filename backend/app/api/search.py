from __future__ import annotations

import logging

from fastapi import APIRouter, File, Form, UploadFile, HTTPException, Query
from typing import Optional

from app.models.schemas import SearchRequest, SearchResponse, PriceComparison
from app.search.similarity import get_search_engine

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/search", tags=["search"])


@router.post("/", response_model=SearchResponse)
async def search_products(
    image: UploadFile | None = File(None),
    text_query: str | None = Form(None),
    platforms: str | None = Form(None),
    category: str | None = Form(None),
    min_price: int | None = Form(None),
    max_price: int | None = Form(None),
    gender: str | None = Form(None),
    color: str | None = Form(None),
    season: str | None = Form(None),
    top_k: int = Form(30),
):
    """
    Multimodal fashion search.
    Upload an image and/or provide text to find similar products.
    """
    if image is None and not text_query:
        raise HTTPException(400, "이미지 또는 텍스트 검색어가 필요합니다.")

    image_bytes = None
    if image:
        image_bytes = await image.read()
        if len(image_bytes) > 10 * 1024 * 1024:
            raise HTTPException(400, "이미지 크기는 10MB 이하여야 합니다.")

    platform_list = None
    if platforms:
        platform_list = [p.strip() for p in platforms.split(",") if p.strip()]

    request = SearchRequest(
        text_query=text_query,
        platforms=platform_list,
        category=category,
        min_price=min_price,
        max_price=max_price,
        gender=gender,
        color=color,
        season=season,
        top_k=top_k,
    )

    engine = get_search_engine()
    return await engine.search(image_bytes=image_bytes, request=request)


@router.post("/price-compare", response_model=list[PriceComparison])
async def price_compare(
    image: UploadFile | None = File(None),
    text_query: str | None = Form(None),
    top_k: int = Form(30),
):
    """
    Find similar products and compare prices across platforms.
    """
    if image is None and not text_query:
        raise HTTPException(400, "이미지 또는 텍스트 검색어가 필요합니다.")

    image_bytes = None
    if image:
        image_bytes = await image.read()

    engine = get_search_engine()
    return await engine.price_compare(
        image_bytes=image_bytes,
        text_query=text_query,
        top_k=top_k,
    )
