import json
from collections import Counter
from pathlib import Path

s = json.loads(
    Path(
        "research/evidence/thick_edge_london_fix_liquidity_htf_2026_12_10/"
        "thick_edge_london_fix_liquidity_htf_summary.json"
    ).read_text(encoding="utf-8")
)
rows = s["rows"]
print("status", s.get("status"))
print("n_pass", s.get("headline", {}).get("n_pass"), "/", s.get("headline", {}).get("n_scanned"))
print("reason_tag_counts", s.get("reason_tag_counts"))
c = Counter()
for r in rows:
    for t in r.get("reason_tags") or []:
        if t.startswith("n_is"):
            c["n_is"] += 1
        elif t.startswith("e_is"):
            c["e_is_nonpos"] += 1
        elif t.startswith("e_oos"):
            c["e_oos_nonpos"] += 1
        elif "is_ratio" in t or t.startswith("IS"):
            c["is_ratio"] += 1
        elif "oos_keep" in t or t.startswith("OOS"):
            c["oos_keep"] += 1
print("tag_proxy", dict(c))
dual = [r for r in rows if (r.get("e_r_is") or 0) > 0 and (r.get("e_r_oos") or 0) > 0]
print("dual_pos", len(dual))
for r in sorted(dual, key=lambda x: -(x.get("day_rate_proxy_oos_1pct_risk") or 0)):
    px = 100 * (r.get("day_rate_proxy_oos_1pct_risk") or 0)
    print(
        f"  {r['symbol']} {r['timeframe']} {r['mode_name']}: "
        f"n_is={r['n_is']} e_is={r['e_r_is']:.3f} e_oos={r['e_r_oos']:.3f} proxy={px:.4f}%"
    )
print("--- top pos oos ---")
pos = sorted(
    [r for r in rows if (r.get("e_r_oos") or 0) > 0],
    key=lambda x: -(x.get("day_rate_proxy_oos_1pct_risk") or 0),
)[:8]
for r in pos:
    px = 100 * (r.get("day_rate_proxy_oos_1pct_risk") or 0)
    print(
        f"  {r['symbol']} {r['timeframe']} {r['mode_name']}: "
        f"n_is={r['n_is']} e_is={r['e_r_is']:.3f} e_oos={r['e_r_oos']:.3f} "
        f"proxy={px:.4f}% tags={r.get('reason_tags')}"
    )
print("next", s.get("next_family"))
print("ENABLE", s.get("ENABLE"))
print("success", s.get("success_claim_3y_100x"))
