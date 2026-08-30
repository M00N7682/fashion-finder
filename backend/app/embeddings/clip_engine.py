"""
Production-grade CLIP embedding engine for fashion image/text similarity.

Uses OpenCLIP ViT-L/14 (LAION-2B) as the base model.
For maximum fashion accuracy, switch to patrickjohncyh/fashion-clip
by setting CLIP_MODEL_NAME=fashion-clip in config.

The engine supports:
- Single image embedding
- Batch image embedding (GPU-accelerated)
- Text embedding with fashion-aware prompt engineering
- Combined image+text multimodal embedding (weighted fusion)
"""
from __future__ import annotations

import logging
from io import BytesIO
from pathlib import Path

import numpy as np
import open_clip
import torch
from PIL import Image

from app.config import settings

logger = logging.getLogger(__name__)

FASHION_PROMPT_TEMPLATES = [
    "a photo of a {}",
    "a fashion product photo of a {}",
    "a {} clothing item",
    "a {} for sale on a fashion website",
    "a clean product image of a {}",
    "a studio photo of a {} fashion item",
]

_engine_instance: CLIPEngine | None = None


class CLIPEngine:
    def __init__(self):
        self._model = None
        self._preprocess = None
        self._tokenizer = None
        self._device = None
        self._loaded = False

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def load(self):
        if self._loaded:
            return

        logger.info(
            "Loading CLIP model: %s (%s)",
            settings.CLIP_MODEL_NAME,
            settings.CLIP_PRETRAINED,
        )

        if torch.cuda.is_available():
            self._device = torch.device("cuda")
        elif torch.backends.mps.is_available():
            self._device = torch.device("mps")
        else:
            self._device = torch.device("cpu")

        logger.info("Using device: %s", self._device)

        model, _, preprocess = open_clip.create_model_and_transforms(
            settings.CLIP_MODEL_NAME,
            pretrained=settings.CLIP_PRETRAINED,
            device=self._device,
        )
        model.eval()

        self._model = model
        self._preprocess = preprocess
        self._tokenizer = open_clip.get_tokenizer(settings.CLIP_MODEL_NAME)
        self._loaded = True
        logger.info("CLIP model loaded successfully on %s", self._device)

    def _ensure_loaded(self):
        if not self._loaded:
            self.load()

    @torch.no_grad()
    def embed_image(self, image: Image.Image) -> np.ndarray:
        self._ensure_loaded()
        image_tensor = self._preprocess(image).unsqueeze(0).to(self._device)
        features = self._model.encode_image(image_tensor)
        features = features / features.norm(dim=-1, keepdim=True)
        return features.cpu().numpy().flatten().astype(np.float32)

    @torch.no_grad()
    def embed_image_from_bytes(self, image_bytes: bytes) -> np.ndarray:
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
        return self.embed_image(image)

    @torch.no_grad()
    def embed_image_from_path(self, path: str | Path) -> np.ndarray:
        image = Image.open(path).convert("RGB")
        return self.embed_image(image)

    @torch.no_grad()
    def embed_images_batch(self, images: list[Image.Image]) -> np.ndarray:
        """Batch embed images. Returns (N, D) array."""
        self._ensure_loaded()
        batch_size = settings.EMBEDDING_BATCH_SIZE
        all_features = []

        for i in range(0, len(images), batch_size):
            batch = images[i : i + batch_size]
            tensors = torch.stack(
                [self._preprocess(img) for img in batch]
            ).to(self._device)
            features = self._model.encode_image(tensors)
            features = features / features.norm(dim=-1, keepdim=True)
            all_features.append(features.cpu().numpy())

        return np.vstack(all_features).astype(np.float32)

    @torch.no_grad()
    def embed_text(self, text: str) -> np.ndarray:
        self._ensure_loaded()
        tokens = self._tokenizer([text]).to(self._device)
        features = self._model.encode_text(tokens)
        features = features / features.norm(dim=-1, keepdim=True)
        return features.cpu().numpy().flatten().astype(np.float32)

    @torch.no_grad()
    def embed_text_with_prompts(self, text: str) -> np.ndarray:
        """
        Embed text using multiple fashion-specific prompt templates,
        then average the embeddings for better retrieval quality.
        """
        self._ensure_loaded()
        prompted_texts = [tmpl.format(text) for tmpl in FASHION_PROMPT_TEMPLATES]
        tokens = self._tokenizer(prompted_texts).to(self._device)
        features = self._model.encode_text(tokens)
        features = features / features.norm(dim=-1, keepdim=True)
        avg_features = features.mean(dim=0, keepdim=True)
        avg_features = avg_features / avg_features.norm(dim=-1, keepdim=True)
        return avg_features.cpu().numpy().flatten().astype(np.float32)

    @torch.no_grad()
    def embed_multimodal(
        self,
        image: Image.Image | None = None,
        text: str | None = None,
        image_weight: float = 0.7,
        text_weight: float = 0.3,
    ) -> np.ndarray:
        """
        Fuse image and text embeddings with configurable weights.
        Image is weighted higher by default since visual similarity
        is the primary signal for fashion search.
        """
        if image is None and text is None:
            raise ValueError("At least one of image or text must be provided")

        self._ensure_loaded()
        combined = np.zeros(settings.EMBEDDING_DIM, dtype=np.float32)

        if image is not None and text is not None:
            img_emb = self.embed_image(image)
            txt_emb = self.embed_text_with_prompts(text)
            combined = image_weight * img_emb + text_weight * txt_emb
        elif image is not None:
            combined = self.embed_image(image)
        else:
            combined = self.embed_text_with_prompts(text)

        norm = np.linalg.norm(combined)
        if norm > 0:
            combined = combined / norm
        return combined

    @torch.no_grad()
    def compute_similarity(
        self, embedding_a: np.ndarray, embedding_b: np.ndarray
    ) -> float:
        return float(np.dot(embedding_a, embedding_b))


def get_clip_engine() -> CLIPEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = CLIPEngine()
    return _engine_instance
