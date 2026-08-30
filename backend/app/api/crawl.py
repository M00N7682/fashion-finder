from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter, BackgroundTasks, Query

from app.crawlers.manager import crawl_and_store, get_crawl_stats, CRAWLERS

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/crawl", tags=["crawl"])

_active_jobs: dict[str, dict] = {}


@router.post("/start")
async def start_crawl(
    background_tasks: BackgroundTasks,
    platform: str = Query(..., description="Platform: musinsa, ably, 29cm"),
    category: str | None = Query(None),
    max_pages: int = Query(5, ge=1, le=100),
    embed: bool = Query(True),
):
    if platform not in CRAWLERS:
        return {"error": f"Unknown platform. Available: {list(CRAWLERS.keys())}"}

    if platform in _active_jobs and _active_jobs[platform].get("status") == "running":
        return {"message": f"{platform} 크롤링이 이미 진행 중입니다.", "status": "running"}

    _active_jobs[platform] = {"status": "running", "stats": None}

    async def _run():
        try:
            stats = await crawl_and_store(
                platform=platform,
                category=category,
                max_pages=max_pages,
                embed=embed,
            )
            _active_jobs[platform] = {"status": "completed", "stats": stats}
        except Exception as e:
            logger.error("Crawl job failed: %s", e)
            _active_jobs[platform] = {"status": "failed", "error": str(e)}

    background_tasks.add_task(_run)
    return {
        "message": f"{platform} 크롤링을 시작했습니다.",
        "platform": platform,
        "category": category,
        "max_pages": max_pages,
    }


@router.post("/start-all")
async def start_crawl_all(
    background_tasks: BackgroundTasks,
    max_pages: int = Query(3, ge=1, le=50),
    embed: bool = Query(True),
):
    started = []
    for platform in CRAWLERS:
        if platform in _active_jobs and _active_jobs[platform].get("status") == "running":
            continue
        _active_jobs[platform] = {"status": "running", "stats": None}

        async def _run(p=platform):
            try:
                stats = await crawl_and_store(platform=p, max_pages=max_pages, embed=embed)
                _active_jobs[p] = {"status": "completed", "stats": stats}
            except Exception as e:
                _active_jobs[p] = {"status": "failed", "error": str(e)}

        background_tasks.add_task(_run)
        started.append(platform)

    return {"message": "전체 크롤링을 시작했습니다.", "started": started}


@router.get("/status")
async def crawl_status():
    stats = await get_crawl_stats()
    return {
        "jobs": _active_jobs,
        "database": stats,
    }


@router.get("/categories/{platform}")
async def get_platform_categories(platform: str):
    if platform not in CRAWLERS:
        return {"error": f"Unknown platform. Available: {list(CRAWLERS.keys())}"}

    from app.crawlers.manager import get_crawler
    crawler = get_crawler(platform)
    categories = await crawler.get_categories()
    await crawler.close()
    return {"platform": platform, "categories": categories}
