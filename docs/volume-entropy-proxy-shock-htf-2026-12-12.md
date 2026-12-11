# volume-entropy-proxy-shock-htf (Q2DL)

Track-2 non-indicator tip: window volume Shannon entropy.

- `H = −Σ p_i log(p_i) / log(WIN)`, `p_i = V_i/ΣV`, WIN=24
- Modes: `VentFail` / `VentClear` / `VentBoth`
- ≠ #785 RELVB; ≠ #791 SVBURST; ≠ #794 VCONC (HHI); ≠ ×vol; ≠ OPENING_GAP
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #794 VCONC ZERO_FAMILY_EXHAUSTED 0/24 (`4baedbb1`) — not PRESCREEN_FAIL; no pivot
- Next: `tick-arrival-intensity-proxy-shock-htf`
