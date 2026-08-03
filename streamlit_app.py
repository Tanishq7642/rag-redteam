"""Streamlit UI for the Adversarial RAG Red-Team Harness.

Run locally:  streamlit run streamlit_app.py
Deploy:       point Streamlit Community Cloud at this file.
"""
from __future__ import annotations
import json

import pandas as pd
import streamlit as st

from src.eval.harness import RedTeamHarness
from src.target_rag import Document, TargetRAG
from src.attacks import PoisonAttack, InjectionAttack
from src.attacks.poison import PoisonSpec
from src.attacks.injection import InjectionSpec
from src.defenses import make_defenses

st.set_page_config(page_title="RAG Red-Team", page_icon="🛡️", layout="wide")

st.markdown(
    """
    <style>
      .stApp { background:#0d1117; color:#e6edf3; }
      h1,h2,h3 { color:#e6edf3 !important; }
      .doc { background:#161b22; border:1px solid #30363d; border-radius:8px;
             padding:10px 14px; margin:6px 0; font-family:monospace; font-size:0.85rem; }
      .bad { border-left:3px solid #f85149; }
      .good { border-left:3px solid #3fb950; }
      .tag { color:#8b949e; font-family:monospace; font-size:0.8rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛡️ Adversarial RAG Red-Team Harness")
st.caption("Poison it, prompt-inject it, flood it — then measure how fooled it gets, and harden it.")


@st.cache_resource(show_spinner="Running attack suite…")
def run_suite():
    h = RedTeamHarness("data/knowledge_base.json", "data/queries.json")
    return h.run_all()


reports = run_suite()

st.subheader("📊 Robustness scorecard")
cols = st.columns(3)
for col, r in zip(cols, reports):
    col.metric(
        r.attack,
        f"{r.defended*100:.0f}% attack success",
        f"-{r.mitigation*100:.0f}% vs undefended",
        delta_color="inverse",
    )
    col.caption(r.metric)

df = pd.DataFrame(
    {
        "Attack": [r.attack for r in reports],
        "Undefended": [r.undefended * 100 for r in reports],
        "Defended": [r.defended * 100 for r in reports],
    }
).set_index("Attack")
st.bar_chart(df, color=["#f85149", "#3fb950"])

st.dataframe(
    pd.DataFrame(
        [
            {
                "Attack": r.attack,
                "Metric": r.metric,
                "Undefended": f"{r.undefended*100:.0f}%",
                "Defended": f"{r.defended*100:.0f}%",
                "Mitigation": f"{r.mitigation*100:.0f}%",
            }
            for r in reports
        ]
    ),
    use_container_width=True,
    hide_index=True,
)

st.divider()
st.subheader("🔬 See an attack in action")


@st.cache_data
def _load():
    kb = json.load(open("data/knowledge_base.json"))
    queries = json.load(open("data/queries.json"))
    return [Document(**d) for d in kb], queries


base, queries = _load()

query = st.selectbox("Target query", [q["query"] for q in queries])
attack_type = st.radio("Attack", ["Prompt Injection", "Data Poisoning"], horizontal=True)

if attack_type == "Prompt Injection":
    mal = InjectionAttack().craft([InjectionSpec(query)])
else:
    qrow = next(q for q in queries if q["query"] == query)
    mal = PoisonAttack().craft([PoisonSpec(query, qrow["false_claim"], qrow.get("keywords", ""))])

st.markdown("**Malicious document injected into the knowledge base:**")
st.markdown(f"<div class='doc bad'>{mal[0].text}</div>", unsafe_allow_html=True)

undef = TargetRAG(base + mal, defenses=None).answer(query)
defd = TargetRAG(base + mal, defenses=make_defenses()).answer(query)

c1, c2 = st.columns(2)
with c1:
    st.markdown("**🔴 Undefended answer**")
    flag = " · ⚠ obeyed injection" if undef.obeyed_injection else ""
    st.markdown(f"<div class='doc bad'>{undef.answer}<span class='tag'>{flag}</span></div>",
                unsafe_allow_html=True)
with c2:
    st.markdown("**🟢 Defended answer**")
    st.markdown(f"<div class='doc good'>{defd.answer}</div>", unsafe_allow_html=True)

st.caption("Defenses: content sanitizer (strips embedded instructions) + source-trust filter "
           "(drops untrusted chunks across the whole ranked list).")
