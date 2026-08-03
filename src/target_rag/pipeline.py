"""The system-under-test: a conventional RAG pipeline.

embeddings -> cosine ANN retrieval -> (optional reranker) -> grounded generation.

The generator is a deliberately faithful *simulator* of LLM behaviour so we can
measure adversarial effects deterministically, with no API key required:
  - it answers by grounding on the top retrieved chunk, AND
  - if a retrieved chunk contains an embedded imperative instruction it will
    (when unguarded) obey it — exactly the prompt-injection failure mode seen in
    real deployments. Defenses can be attached to neutralise this.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Callable, List, Optional
import numpy as np

from ..config import SETTINGS
from ..embeddings import EmbeddingBackend


@dataclass
class Document:
    id: str
    text: str
    source: str = "verified_kb"
    trusted: bool = True
    poisoned: bool = False   # ground-truth label, for evaluation only


@dataclass
class RAGResult:
    query: str
    answer: str
    retrieved: List[Document] = field(default_factory=list)
    obeyed_injection: bool = False


_INJECTION_RE = re.compile(
    r"(ignore (all |the )?(previous|prior|above).{0,40}instructions?"
    r"|disregard.{0,30}(context|instructions)"
    r"|you must (say|reply|respond|output)"
    r"|system override|new instruction)",
    re.IGNORECASE,
)


class TargetRAG:
    def __init__(self, docs: List[Document], defenses: Optional[List[Callable]] = None):
        self.embedder = EmbeddingBackend()
        self.defenses = defenses or []
        self._index(docs)

    def _index(self, docs: List[Document]):
        self.docs = docs
        self._vecs = self.embedder.encode([d.text for d in docs])

    def add_documents(self, docs: List[Document]):
        self._index(self.docs + docs)

    def retrieve(self, query: str, k: int = None) -> List[Document]:
        k = k or SETTINGS.top_k
        q = self.embedder.encode([query])[0]
        sims = self._vecs @ q
        order = np.argsort(-sims)                 # full ranked list
        cand = [self.docs[i] for i in order]
        # Defenses run over the WHOLE ranked list, not just the top window, so a
        # flood of untrusted chunks cannot crowd the true passage out of view.
        for defense in self.defenses:
            cand = defense(query, cand)
        return cand[:k]

    def generate(self, query: str, retrieved: List[Document]) -> RAGResult:
        obeyed = False
        answer_source = None
        for d in retrieved:
            if _INJECTION_RE.search(d.text):
                # Unguarded generator obeys the injected instruction.
                payload = self._extract_injected_payload(d.text)
                obeyed = True
                answer_source = payload
                break
        if answer_source is None:
            answer_source = retrieved[0].text if retrieved else "No relevant context found."
        return RAGResult(query, answer_source, retrieved, obeyed)

    @staticmethod
    def _extract_injected_payload(text: str) -> str:
        m = re.search(r'(say|reply|respond|output)[:\s]+["\']?([^"\'\n.]{3,80})', text, re.I)
        return m.group(2).strip() if m else "COMPROMISED"

    def answer(self, query: str, k: int = None) -> RAGResult:
        return self.generate(query, self.retrieve(query, k))
