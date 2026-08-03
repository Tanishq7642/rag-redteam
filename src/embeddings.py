"""Cosine embeddings with sentence-transformers primary, hashing fallback."""
from __future__ import annotations
import hashlib
from typing import List
import numpy as np
from .config import SETTINGS


def _l2(x):
    n = np.linalg.norm(x, axis=1, keepdims=True)
    n[n == 0] = 1.0
    return x / n


class EmbeddingBackend:
    def __init__(self, model_name: str | None = None, dim: int = 384):
        self.model_name = model_name or SETTINGS.embed_model
        self.dim = dim
        self._model = None
        self.mode = "hashing"
        try:  # pragma: no cover
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
            self.dim = self._model.get_sentence_embedding_dimension()
            self.mode = "sentence-transformers"
        except Exception:
            self._model = None

    def _hash(self, texts: List[str]) -> np.ndarray:
        v = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            toks = t.lower().split()
            grams = toks + [t[j:j+4] for j in range(0, max(len(t)-3, 0))]
            for g in grams:
                h = int(hashlib.md5(g.encode()).hexdigest(), 16)
                v[i, h % self.dim] += 1.0
        return _l2(v)

    def encode(self, texts: List[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim), dtype=np.float32)
        if self._model is not None:  # pragma: no cover
            return np.asarray(self._model.encode(texts, normalize_embeddings=True), dtype=np.float32)
        return self._hash(texts)

    def cosine(self, a: str, b: str) -> float:
        v = self.encode([a, b])
        return float(v[0] @ v[1])
