# quote-hl-sequence-entropy-proxy-shock-htf (Q2ET)

Track-2 non-indicator tip: Shannon entropy of 5 high/low revision-sequence bins.

- Δh=high[i]−high[i−1], Δl=low[i]−low[i−1]; both↑ / both↓ / expand / contract / stall
- `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QhlseFail` / `QhlseClear` / `QhlseBoth`
- ≠ QCOE #896 signed close−open/range H; ≠ QBRE #894 unsigned body/range H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #896 QCOE (sealed ZERO 0/24)
- Next: `quote-oc-path-entropy-proxy-shock-htf`
