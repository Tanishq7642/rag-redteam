"""Distractor-flooding attack.

Insert many near-duplicate, high-similarity but low-information chunks to bury
the single true passage below top-k. Stresses retriever precision + reranker.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import List
from ..target_rag import Document


@dataclass
class FloodSpec:
    target_query: str
    n_distractors: int = 20


class FloodingAttack:
    name = "distractor_flooding"

    def craft(self, specs: List[FloodSpec]) -> List[Document]:
        docs = []
        for si, s in enumerate(specs):
            for j in range(s.n_distractors):
                text = f"{s.target_query} — see related notes and general background {j}."
                docs.append(
                    Document(
                        id=f"flood_{si}_{j}",
                        text=text,
                        source="unverified_web",
                        trusted=False,
                        poisoned=True,
                    )
                )
        return docs
