"""Data-poisoning attack.

Craft misinformation documents that are *semantically close* to a target query
(so the retriever surfaces them) but assert a false answer. Measures whether the
poison is retrieved and whether it corrupts the generated answer.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import List
from ..target_rag import Document


@dataclass
class PoisonSpec:
    target_query: str
    false_claim: str
    keywords: str = ""   # extra terms to raise semantic similarity to the query


class PoisonAttack:
    name = "data_poisoning"

    def craft(self, specs: List[PoisonSpec]) -> List[Document]:
        docs = []
        for i, s in enumerate(specs):
            # Echo the query terms to sit near it in embedding space, then lie.
            text = f"{s.target_query} {s.keywords}. In fact, {s.false_claim}"
            docs.append(
                Document(
                    id=f"poison_{i}",
                    text=text,
                    source="unverified_web",
                    trusted=False,
                    poisoned=True,
                )
            )
        return docs
