"""Run the full red-team suite and emit a scorecard.

Usage:  python -m src.run_redteam
"""
from __future__ import annotations
import os

from .eval.harness import RedTeamHarness
from .eval import scorecard


def main():
    harness = RedTeamHarness("data/knowledge_base.json", "data/queries.json")
    reports = harness.run_all()

    os.makedirs("reports", exist_ok=True)
    scorecard.to_json(reports, "reports/scorecard.json")
    md = scorecard.to_markdown(reports)
    with open("reports/scorecard.md", "w") as f:
        f.write("# RAG Robustness Scorecard\n\n" + md + "\n")
    charted = scorecard.to_chart(reports, "reports/scorecard.png")

    print("=" * 70)
    print("ADVERSARIAL RAG RED-TEAM — RESULTS")
    print("=" * 70)
    print(md)
    print()
    for r in reports:
        print(f"• {r.attack}: {r.metric} {r.undefended*100:.0f}% → "
              f"{r.defended*100:.0f}%  (mitigated {r.mitigation*100:.0f}%)")
    print()
    print("Wrote reports/scorecard.json, reports/scorecard.md",
          "+ reports/scorecard.png" if charted else "(chart skipped: matplotlib missing)")


if __name__ == "__main__":
    main()
