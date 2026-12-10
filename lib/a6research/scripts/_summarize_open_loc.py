"""Summarize open-location evidence for the doc."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

p = Path("research/evidence/thick_edge_open_location_trend_htf_2026_12_10/lines")
tags: Counter[str] = Counter()
rows = []
for f in sorted(p.glob("*_evidence.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    n_is = int(d.get("n_is") or 0)
    e_is = float(d.get("e_r_is") or 0)
    e_oos = float(d.get("e_r_oos") or 0)
    proxy = float(d.get("day_rate_proxy_oos_1pct_risk") or 0)
    gate = d.get("is_stable") or {}
    fr = []
    if isinstance(gate, dict):
        fr = gate.get("fail_reasons") or gate.get("reasons") or gate.get("failures") or []
        oos_keep = gate.get("oos_keep")
        is_ratio = gate.get("is_ratio")
        if oos_keep is None and isinstance(gate.get("detail"), dict):
            oos_keep = gate["detail"].get("oos_keep")
            is_ratio = gate["detail"].get("is_ratio")
    else:
        oos_keep = None
        is_ratio = None
    if not fr:
        if n_is < 100:
            fr.append("n_is")
        if e_is <= 0:
            fr.append("e_is_nonpos")
        elif e_is < 0.03:
            fr.append("e_is_knife")
        if e_oos <= 0:
            fr.append("e_oos_nonpos")
        if oos_keep is not None and float(oos_keep) < 0.5:
            fr.append("oos_keep")
        if is_ratio is not None and float(is_ratio) < 0.6:
            fr.append("is_ratio")
    else:
        mapped = []
        for x in fr:
            xs = str(x)
            if "n_is" in xs:
                mapped.append("n_is")
            elif "e_oos" in xs and ("<=" in xs or "nonpos" in xs or e_oos <= 0):
                mapped.append("e_oos_nonpos")
            elif "e_is" in xs and ("knife" in xs or "0.03" in xs):
                mapped.append("e_is_knife")
            elif "e_is" in xs and ("<=" in xs or "nonpos" in xs or e_is <= 0):
                mapped.append("e_is_nonpos")
            elif "oos_keep" in xs or "OOS_decay" in xs:
                mapped.append("oos_keep")
            elif "is_ratio" in xs or "IS≪" in xs or "IS<<" in xs:
                mapped.append("is_ratio")
            else:
                mapped.append(xs[:40])
        fr = mapped
    for t in fr:
        tags[t] += 1
    rows.append(
        {
            "cell": d["cell_id"],
            "n_is": n_is,
            "e_is": e_is,
            "e_oos": e_oos,
            "proxy": proxy,
            "oos_keep": oos_keep,
            "is_ratio": is_ratio,
            "fr": fr,
            "gate": gate,
        }
    )

tags2: Counter[str] = Counter()
for r in rows:
    g = r["gate"] if isinstance(r["gate"], dict) else {}
    for x in g.get("fail_reasons") or []:
        xs = str(x)
        if xs.startswith("n_is"):
            tags2["n_is"] += 1
        elif "e_oos<=" in xs:
            tags2["e_oos_nonpos"] += 1
        elif "e_is<=" in xs:
            tags2["e_is_nonpos"] += 1
        elif "0.03" in xs and "e_is" in xs:
            tags2["e_is_knife"] += 1
        elif "oos_keep" in xs or "OOS_decay" in xs:
            tags2["oos_keep"] += 1
        elif "is_ratio" in xs or "IS≪" in xs or "IS<<" in xs:
            tags2["is_ratio"] += 1
        else:
            tags2[xs[:48]] += 1
print("tags_derived", dict(tags))
print("tags_gate", dict(tags2))
print("sample_gate_keys", list(rows[12]["gate"].keys()) if isinstance(rows[12]["gate"], dict) else rows[12]["gate"])
print("sample_gate", rows[12]["gate"])
print("TOP_PROXY")
for r in sorted(rows, key=lambda x: -x["proxy"])[:8]:
    short = r["cell"].replace("-OPENLOCHTF-", " ")
    print(
        f"{short} n={r['n_is']} e_is={r['e_is']:+.3f} e_oos={r['e_oos']:+.3f} "
        f"proxy={r['proxy']*100:.4f}% fr={r['fr']}"
    )
print("STRUCT")
for r in sorted(
    rows,
    key=lambda x: (
        0 if x["e_is"] > 0 and x["e_oos"] > 0 else 1,
        -x["n_is"],
        -x["e_is"],
    ),
)[:8]:
    print(
        f"{r['cell']} n={r['n_is']} e_is={r['e_is']:+.3f} e_oos={r['e_oos']:+.3f} "
        f"proxy={r['proxy']*100:.4f}% ok={r['oos_keep']} ir={r['is_ratio']} fr={r['fr']}"
    )
