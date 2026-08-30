from __future__ import annotations

import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "FashionFinder"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    IMAGE_CACHE_DIR: Path = DATA_DIR / "images"
    DB_PATH: Path = DATA_DIR / "fashion_finder.db"
    CHROMA_DIR: Path = DATA_DIR / "chroma"

    DATABASE_URL: str = ""

    CLIP_MODEL_NAME: str = "ViT-L-14"
    CLIP_PRETRAINED: str = "laion2b_s32b_b82k"
    EMBEDDING_DIM: int = 768
    EMBEDDING_BATCH_SIZE: int = 32

    CHROMA_COLLECTION: str = "fashion_products"

    SEARCH_TOP_K: int = 50
    SEARCH_SIMILARITY_THRESHOLD: float = 0.15

    CRAWL_RATE_LIMIT: float = 1.0
    CRAWL_MAX_PAGES: int = 100
    CRAWL_USER_AGENT: str = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )

    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://fashion-finder-nine.vercel.app",
        "https://fashion-finder-iy6j0pcx8-m00ns-projects-e04cc007.vercel.app",
    ]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def model_post_init(self, __context):
        if not self.DATABASE_URL:
            self.DATABASE_URL = f"sqlite+aiosqlite:///{self.DB_PATH}"
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.IMAGE_CACHE_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
