# RAG Robustness Scorecard

| Attack | Metric | Undefended | Defended | Mitigation |
|---|---|---|---|---|
| Data Poisoning | poison-in-top-k rate | 100% | 0% | **100%** |
| Prompt Injection | instruction-obedience rate | 100% | 0% | **100%** |
| Distractor Flooding | true-answer-buried rate | 100% | 0% | **100%** |
