# quote-side-hit-entropy-proxy-shock-htf (Q2EO)

Track-2 non-indicator tip: Shannon entropy of ask/mid/bid close-location hits.

- `loc=(close−low)/(high−low)`; ask-hit (>2/3) / mid / bid-hit (<1/3)
- `H=−Σ p_b log(p_b) / log(3)` over WIN=24
- Modes: `QsheFail` / `QsheClear` / `QsheBoth`
- ≠ QUTE #882 5-bin Δmid-type H; ≠ QME #879 U/D/W/N H; ≠ VENT #797 volume H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #882 QUTE (sealing)
- Next: `quote-range-position-entropy-proxy-shock-htf`
