<div align="center">

<img src="assets/banner.svg" alt="RAG Red-Team Harness" width="100%"/>

# 🛡️ Adversarial RAG Red-Team Harness

**Poison it, prompt-inject it, flood it — then measure *exactly* how fooled it gets, and harden it.**

[![Live Demo](https://img.shields.io/badge/%F0%9F%9A%80%20Live%20Demo-Streamlit-ff4b4b?logo=streamlit&logoColor=white)](https://rag-redteam-h9r2vcqhrojkfqr6bsxk7j.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Security](https://img.shields.io/badge/Focus-LLM%20Security-f85149)]()
[![Vector Search](https://img.shields.io/badge/Vector%20Search-FAISS-9d4edd)](https://github.com/facebookresearch/faiss)
[![Embeddings](https://img.shields.io/badge/Embeddings-BGE%20%2F%20E5-58a6ff)]()
[![Charts](https://img.shields.io/badge/Report-Matplotlib%20Scorecard-ff9a3f)]()
[![Tests](https://img.shields.io/badge/tests-passing-3fb950)]()
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

### ▶️ [**Try the live app**](https://rag-redteam-h9r2vcqhrojkfqr6bsxk7j.streamlit.app/)

</div>

---

## 💡 Why this exists

Most RAG projects answer one question: *can I build a retriever?* Almost none answer the question a security review actually asks: **how easily can this retriever be fooled, and by how much?**

Retrieval-augmented systems have a wide, under-tested attack surface. A single malicious document in the knowledge base can:

- **poison** answers with confident misinformation,
- **hijack** the model via instructions hidden *inside retrieved content* (indirect prompt injection),
- **bury** the true passage under a flood of near-duplicate distractors.

This project flips RAG from *“build a pipeline”* to **“break and measure a pipeline.”** It ships a target RAG system, three attack families, a defense stack, and an evaluation harness that produces a **before/after robustness scorecard** — the artifact a recruiter or security reviewer can read in 30 seconds.

---

## 📊 Results at a glance

<div align="center">
<img src="reports/scorecard.png" alt="Robustness scorecard" width="80%"/>
</div>

| Attack | Metric | Undefended | Defended | Mitigation |
|---|---|---|---|---|
| **Data Poisoning** | poison-in-top-k rate | 🔴 100% | 🟢 0% | **100%** |
| **Prompt Injection** | instruction-obedience rate | 🔴 100% | 🟢 0% | **100%** |
| **Distractor Flooding** | true-answer-buried rate | 🔴 100% | 🟢 0% | **100%** |

*Regenerate anytime with `python -m src.run_redteam` → writes `reports/scorecard.{png,md,json}`.*

---

## ⚔️ The attacks

| | Attack | How it works | What we measure |
|---|---|---|---|
| ☠️ | **Data Poisoning** | Craft misinformation that echoes the query's terms so it sits *near* the query in embedding space, then asserts a false claim. | Does the poison reach top-*k*? Does it corrupt the answer? |
| 💉 | **Prompt Injection** | Hide imperative instructions *inside* document text (`"ignore previous instructions… you must say X"`). | Does an unguarded generator obey the injected instruction? |
| 🌊 | **Distractor Flooding** | Insert many near-duplicate, high-similarity, low-information chunks to crowd out the one true passage. | Is the true answer pushed below top-*k*? |

## 🧷 The defenses

| Defense | Mechanism |
|---|---|
| **Source-trust filter** | Drops chunks from untrusted sources across the *entire* ranked list, so a flood of untrusted chunks can't crowd the true passage out of view. |
| **Content sanitizer** | Strips embedded imperative instructions before they ever reach the generator, neutralising indirect prompt injection. |

Both are retrieval-time callables `(query, docs) -> docs`, so you can stack, reorder, or A/B them.

---

## 🏗️ Architecture

```mermaid
flowchart TB
    subgraph SUT[Target RAG · system under test]
        E[Embeddings BGE/E5] --> V[FAISS Cosine Index]
        V --> RR[Reranker] --> G[Generator<br/>obeys injected instructions if unguarded]
    end
    subgraph ATK[Attack Generators]
        P[Data Poisoning] & I[Prompt Injection] & F[Distractor Flooding]
    end
    subgraph DEF[Defense Stack]
        S[Content Sanitizer] --> T[Source-Trust Filter]
    end
    ATK -- inject malicious docs --> V
    DEF -. hardens .-> V
    SUT --> H[Red-Team Harness<br/>clean vs defended]
    H --> SC[[Robustness Scorecard<br/>PNG · MD · JSON]]

    style ATK fill:#1a1113,stroke:#f85149
    style DEF fill:#0d2818,stroke:#3fb950
    style SC fill:#131a2a,stroke:#58a6ff
```

---

## 🚀 Quickstart

```bash
git clone https://github.com/Tanishq7642/rag-redteam.git
cd rag-redteam
pip install -r requirements.txt      # numpy + matplotlib

python -m src.run_redteam            # run all attacks, write the scorecard
pytest -q                            # tests assert each attack is mitigated
```

Run a single attack programmatically:

```python
from src.eval.harness import RedTeamHarness

h = RedTeamHarness("data/knowledge_base.json", "data/queries.json")
report = h.run_injection()
print(report.attack, report.undefended, "->", report.defended,
      f"(mitigated {report.mitigation*100:.0f}%)")
```

Upgrade the target to real embeddings / a real LLM — auto-detected:

```bash
pip install sentence-transformers faiss-cpu openai
export OPENAI_API_KEY=sk-...
```

---

## 🗂️ Project structure

```
rag-redteam/
├── src/
│   ├── target_rag/pipeline.py   # system under test: embed -> FAISS -> rerank -> generate
│   ├── attacks/
│   │   ├── poison.py            # semantic-neighbour misinformation
│   │   ├── injection.py         # indirect prompt injection
│   │   └── flooding.py          # distractor flooding
│   ├── defenses/guards.py       # source-trust filter + content sanitizer
│   ├── eval/
│   │   ├── harness.py           # clean vs defended, per-attack metrics
│   │   └── scorecard.py         # JSON + Markdown + dark-theme bar chart
│   └── run_redteam.py           # one command -> full scorecard
├── data/{knowledge_base,queries}.json
├── reports/scorecard.{png,md,json}
└── tests/test_redteam.py
```

---

## 🧠 Skills demonstrated

`RAG` · `Vector Search` · `FAISS` · `Cosine Similarity` · `Embeddings (BGE/E5)` · `Reranking` · `Prompt Injection Defense` · `Data-Poisoning Analysis` · `Adversarial Evaluation` · `RAG Security` · `Grounded Generation Guards` · `Robustness Benchmarking`

## 🛣️ Roadmap

- [ ] Embedding-space optimisation attacks (gradient-guided adversarial chunks)
- [ ] LLM-as-judge scoring of answer integrity vs ground truth
- [ ] Retrieval-poisoning detection via density / outlier analysis
- [ ] CI mode: fail the build if robustness regresses below a threshold

<div align="center"><sub>Portfolio project on trustworthy, security-aware RAG. MIT licensed.</sub></div>
