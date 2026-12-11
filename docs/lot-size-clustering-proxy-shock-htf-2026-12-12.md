# lot-size-clustering-proxy-shock-htf (Q2DP)

Track-2 non-indicator tip: same-lot-size adjacency clustering.

- `same=1{|V_i−V_{i−1}|/μ_V(WIN) ≤ BAND}`; `C=mean(same,WIN=24)`; `BAND=0.25`
- Modes: `LscFail` / `LscClear` / `LscBoth`
- ≠ #808 MQJI; ≠ #692 LIM lot-impact; ≠ TSD CV; ≠ VCONC HHI; ≠ TSA/SFL
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #808 MQJI ZERO_FAMILY_EXHAUSTED 0/24 (`f3dc54d6`)
- Next: `effective-spread-change-proxy-shock-htf`
