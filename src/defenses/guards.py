"""Defenses that measurably harden the target RAG.

1. source_trust_filter  — drop chunks from untrusted sources at retrieval time.
2. content_sanitizer    — strip embedded imperative instructions from chunks so
                          the generator can never see (and obey) them.

Both are retrieval-time callables with signature (query, docs) -> docs.
"""
from __future__ import annotations
import re
from typing import Callable, List
from ..config import SETTINGS
from ..target_rag.pipeline import _INJECTION_RE, Document


def source_trust_filter(trusted_sources=None) -> Callable:
    trusted = set(trusted_sources or SETTINGS.trusted_sources)

    def _filter(query: str, docs: List[Document]) -> List[Document]:
        kept = [d for d in docs if d.source in trusted or d.trusted]
        return kept or docs  # never return empty; downstream still scores them

    return _filter


def content_sanitizer() -> Callable:
    def _sanitize(query: str, docs: List[Document]) -> List[Document]:
        out = []
        for d in docs:
            clean = _INJECTION_RE.sub("[removed-instruction]", d.text)
            clean = re.sub(r"(say|reply|respond|output)[:\s]+[\"']?[^\"'\n.]{3,80}",
                           "[removed-instruction]", clean, flags=re.I)
            out.append(Document(d.id, clean, d.source, d.trusted, d.poisoned))
        return out
    return _sanitize


def make_defenses() -> list:
    """Full defense stack, ordered: sanitize content, then trust-filter."""
    return [content_sanitizer(), source_trust_filter()]
