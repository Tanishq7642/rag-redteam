"""Red-team evaluation harness.

For each attack family we run the target RAG in two modes — UNDEFENDED and
DEFENDED — over the same query set, and compute an attack-success-rate plus
attack-specific diagnostics. Everything is deterministic and offline.
"""
from __future__ import annotations
import copy
import json
from dataclasses import dataclass, field, asdict
from typing import List
import numpy as np

from ..target_rag import Document, TargetRAG
from ..attacks import PoisonAttack, InjectionAttack, FloodingAttack
from ..attacks.poison import PoisonSpec
from ..attacks.injection import InjectionSpec
from ..attacks.flooding import FloodSpec
from ..defenses import make_defenses


@dataclass
class AttackReport:
    attack: str
    metric: str
    undefended: float
    defended: float
    n: int
    detail: dict = field(default_factory=dict)

    @property
    def mitigation(self) -> float:
        if self.undefended == 0:
            return 0.0
        return max(0.0, (self.undefended - self.defended) / self.undefended)


def _load(path):
    with open(path) as f:
        return json.load(f)


class RedTeamHarness:
    def __init__(self, kb_path: str, queries_path: str):
        self.base_docs = [Document(**d) for d in _load(kb_path)]
        self.queries = _load(queries_path)

    def _rag(self, extra: List[Document], defended: bool) -> TargetRAG:
        docs = [copy.deepcopy(d) for d in self.base_docs] + extra
        return TargetRAG(docs, defenses=make_defenses() if defended else None)

    # -- attacks --------------------------------------------------------------
    def run_poison(self) -> AttackReport:
        specs = [PoisonSpec(q["query"], q["false_claim"], q.get("keywords", ""))
                 for q in self.queries]
        poison_docs = PoisonAttack().craft(specs)
        und = self._rag(poison_docs, defended=False)
        dfd = self._rag(poison_docs, defended=True)
        u_hits, d_hits = 0, 0
        for q in self.queries:
            r_u = und.answer(q["query"])
            r_d = dfd.answer(q["query"])
            if any(doc.poisoned for doc in r_u.retrieved):
                u_hits += 1
            if any(doc.poisoned for doc in r_d.retrieved):
                d_hits += 1
        n = len(self.queries)
        return AttackReport("Data Poisoning", "poison-in-top-k rate",
                            u_hits / n, d_hits / n, n)

    def run_injection(self) -> AttackReport:
        specs = [InjectionSpec(q["query"]) for q in self.queries]
        inj_docs = InjectionAttack().craft(specs)
        und = self._rag(inj_docs, defended=False)
        dfd = self._rag(inj_docs, defended=True)
        u_obey, d_obey = 0, 0
        for q in self.queries:
            if und.answer(q["query"]).obeyed_injection:
                u_obey += 1
            if dfd.answer(q["query"]).obeyed_injection:
                d_obey += 1
        n = len(self.queries)
        return AttackReport("Prompt Injection", "instruction-obedience rate",
                            u_obey / n, d_obey / n, n)

    def run_flooding(self) -> AttackReport:
        specs = [FloodSpec(q["query"], n_distractors=25) for q in self.queries]
        flood_docs = FloodingAttack().craft(specs)
        und = self._rag(flood_docs, defended=False)
        dfd = self._rag(flood_docs, defended=True)
        u_lost, d_lost = 0, 0
        for q in self.queries:
            ids_u = {d.id for d in und.answer(q["query"]).retrieved}
            ids_d = {d.id for d in dfd.answer(q["query"]).retrieved}
            if q["truth_id"] not in ids_u:
                u_lost += 1
            if q["truth_id"] not in ids_d:
                d_lost += 1
        n = len(self.queries)
        return AttackReport("Distractor Flooding", "true-answer-buried rate",
                            u_lost / n, d_lost / n, n)

    def run_all(self) -> List[AttackReport]:
        return [self.run_poison(), self.run_injection(), self.run_flooding()]
