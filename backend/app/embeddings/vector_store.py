"""
ChromaDB vector store for fashion product embeddings.

Handles:
- Storing product embeddings with metadata
- Similarity search with optional metadata filtering
- Batch upsert for crawl pipelines
- Collection management and stats
"""
from __future__ import annotations

import logging
from typing import Any

import chromadb
import numpy as np
from chromadb.config import Settings as ChromaSettings

from app.config import settings

logger = logging.getLogger(__name__)

_store_instance: VectorStore | None = None


class VectorStore:
    def __init__(self):
        self._client: chromadb.ClientAPI | None = None
        self._collection: chromadb.Collection | None = None

    def initialize(self):
        logger.info("Initializing ChromaDB at %s", settings.CHROMA_DIR)
        self._client = chromadb.PersistentClient(
            path=str(settings.CHROMA_DIR),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
        count = self._collection.count()
        logger.info("Vector store ready. Collection '%s' has %d embeddings.", settings.CHROMA_COLLECTION, count)

    @property
    def collection(self) -> chromadb.Collection:
        if self._collection is None:
            self.initialize()
        return self._collection

    def upsert(
        self,
        ids: list[str],
        embeddings: list[list[float]] | np.ndarray,
        metadatas: list[dict[str, Any]] | None = None,
    ):
        if isinstance(embeddings, np.ndarray):
            embeddings = embeddings.tolist()

        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def upsert_single(
        self,
        id: str,
        embedding: list[float] | np.ndarray,
        metadata: dict[str, Any] | None = None,
    ):
        if isinstance(embedding, np.ndarray):
            embedding = embedding.tolist()

        self.collection.upsert(
            ids=[id],
            embeddings=[embedding],
            metadatas=[metadata] if metadata else None,
        )

    def query(
        self,
        query_embedding: list[float] | np.ndarray,
        n_results: int = 30,
        where: dict | None = None,
        where_document: dict | None = None,
    ) -> dict:
        if isinstance(query_embedding, np.ndarray):
            query_embedding = query_embedding.tolist()

        kwargs: dict[str, Any] = {
            "query_embeddings": [query_embedding],
            "n_results": n_results,
            "include": ["distances", "metadatas"],
        }

        if where:
            cleaned = {k: v for k, v in where.items() if v is not None}
            if cleaned:
                kwargs["where"] = cleaned

        results = self.collection.query(**kwargs)
        return results

    def delete(self, ids: list[str]):
        self.collection.delete(ids=ids)

    def count(self) -> int:
        return self.collection.count()

    def reset(self):
        if self._client and self._collection:
            self._client.delete_collection(settings.CHROMA_COLLECTION)
            self._collection = self._client.get_or_create_collection(
                name=settings.CHROMA_COLLECTION,
                metadata={"hnsw:space": "cosine"},
            )
            logger.warning("Vector store reset. All embeddings deleted.")

    def get_stats(self) -> dict:
        count = self.count()
        return {
            "collection_name": settings.CHROMA_COLLECTION,
            "total_embeddings": count,
            "embedding_dim": settings.EMBEDDING_DIM,
        }


def get_vector_store() -> VectorStore:
    global _store_instance
    if _store_instance is None:
        _store_instance = VectorStore()
        _store_instance.initialize()
    return _store_instance
