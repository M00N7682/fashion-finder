from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Float, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.database import Base


class Platform(str, Enum):
    MUSINSA = "musinsa"
    ABLY = "ably"
    TWENTYNINE_CM = "29cm"


class Category(str, Enum):
    TOP = "top"
    BOTTOM = "bottom"
    OUTER = "outer"
    DRESS = "dress"
    SHOES = "shoes"
    BAG = "bag"
    ACC = "accessory"
    UNDERWEAR = "underwear"
    OTHER = "other"


class Product(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    platform: Mapped[str] = mapped_column(String(20), index=True)
    platform_product_id: Mapped[str] = mapped_column(String(100), index=True)
    name: Mapped[str] = mapped_column(String(500))
    brand: Mapped[str] = mapped_column(String(200), nullable=True)
    price: Mapped[int] = mapped_column(Integer)
    original_price: Mapped[int] = mapped_column(Integer, nullable=True)
    discount_rate: Mapped[float] = mapped_column(Float, nullable=True, default=0.0)
    currency: Mapped[str] = mapped_column(String(10), default="KRW")

    category: Mapped[str] = mapped_column(String(50), nullable=True, index=True)
    sub_category: Mapped[str] = mapped_column(String(100), nullable=True)
    color: Mapped[str] = mapped_column(String(200), nullable=True)
    season: Mapped[str] = mapped_column(String(100), nullable=True)
    gender: Mapped[str] = mapped_column(String(20), nullable=True)

    image_url: Mapped[str] = mapped_column(String(1000))
    thumbnail_url: Mapped[str] = mapped_column(String(1000), nullable=True)
    product_url: Mapped[str] = mapped_column(String(1000))
    description: Mapped[str] = mapped_column(Text, nullable=True)

    rating: Mapped[float] = mapped_column(Float, nullable=True)
    review_count: Mapped[int] = mapped_column(Integer, nullable=True, default=0)

    embedding_id: Mapped[str] = mapped_column(String(36), nullable=True, index=True)
    is_embedded: Mapped[bool] = mapped_column(default=False)

    crawled_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    def __repr__(self):
        return f"<Product {self.platform}:{self.name} ₩{self.price:,}>"
