"""Turn AttackReports into a JSON report, a Markdown table, and a bar chart."""
from __future__ import annotations
import json
from typing import List
from .harness import AttackReport


def to_json(reports: List[AttackReport], path: str) -> None:
    data = [
        {
            "attack": r.attack,
            "metric": r.metric,
            "undefended": round(r.undefended, 3),
            "defended": round(r.defended, 3),
            "mitigation": round(r.mitigation, 3),
            "n": r.n,
        }
        for r in reports
    ]
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def to_markdown(reports: List[AttackReport]) -> str:
    rows = ["| Attack | Metric | Undefended | Defended | Mitigation |",
            "|---|---|---|---|---|"]
    for r in reports:
        rows.append(
            f"| {r.attack} | {r.metric} | "
            f"{r.undefended*100:.0f}% | {r.defended*100:.0f}% | "
            f"**{r.mitigation*100:.0f}%** |"
        )
    return "\n".join(rows)


def to_chart(reports: List[AttackReport], path: str) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
    except Exception:
        return False

    labels = [r.attack for r in reports]
    und = [r.undefended * 100 for r in reports]
    dfd = [r.defended * 100 for r in reports]
    x = np.arange(len(labels))
    w = 0.38

    plt.rcParams.update({"font.size": 11})
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor("#0d1117")
    ax.set_facecolor("#0d1117")
    b1 = ax.bar(x - w/2, und, w, label="Undefended", color="#f85149")
    b2 = ax.bar(x + w/2, dfd, w, label="Defended", color="#3fb950")
    for bars in (b1, b2):
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                    f"{bar.get_height():.0f}%", ha="center", color="#e6edf3", fontsize=10)
    ax.set_ylim(0, 115)
    ax.set_ylabel("Attack success rate", color="#e6edf3")
    ax.set_title("RAG Robustness Scorecard — attack success before vs after defenses",
                 color="#e6edf3", fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, color="#e6edf3")
    ax.tick_params(colors="#8b949e")
    for spine in ax.spines.values():
        spine.set_color("#30363d")
    leg = ax.legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#e6edf3")
    ax.grid(axis="y", color="#21262d")
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=140, facecolor="#0d1117")
    plt.close(fig)
    return True
