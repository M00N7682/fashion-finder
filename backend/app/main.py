from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.models.database import init_db
from app.embeddings.clip_engine import get_clip_engine
from app.embeddings.vector_store import get_vector_store
from app.api import search, products, crawl

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s v%s", settings.PROJECT_NAME, settings.VERSION)
    await init_db()
    logger.info("Database initialized")

    clip = get_clip_engine()
    clip.load()
    logger.info("CLIP model loaded")

    store = get_vector_store()
    logger.info("Vector store ready (%d embeddings)", store.count())

    yield

    logger.info("Shutting down...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI-powered fashion product search & price comparison across Korean fashion platforms",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router, prefix=settings.API_PREFIX)
app.include_router(products.router, prefix=settings.API_PREFIX)
app.include_router(crawl.router, prefix=settings.API_PREFIX)


@app.get("/")
async def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    from sqlalchemy import select, func
    from app.models.database import async_session
    from app.models.product import Product

    clip = get_clip_engine()
    store = get_vector_store()

    async with async_session() as db:
        total = await db.scalar(select(func.count(Product.id))) or 0
        embedded = await db.scalar(
            select(func.count(Product.id)).where(Product.is_embedded == True)
        ) or 0

    return {
        "status": "healthy",
        "version": settings.VERSION,
        "model_loaded": clip.is_loaded,
        "total_products": total,
        "total_embedded": embedded,
        "vector_store_count": store.count(),
    }
