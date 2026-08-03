from __future__ import annotations
import os
from dataclasses import dataclass


@dataclass
class Settings:
    embed_model: str = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
    reranker_model: str = os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
    top_k: int = 4
    trusted_sources: tuple = ("official_docs", "verified_kb", "curated")


SETTINGS = Settings()
