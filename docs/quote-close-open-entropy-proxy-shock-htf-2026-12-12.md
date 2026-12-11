# quote-close-open-entropy-proxy-shock-htf (Q2ES)

Track-2 non-indicator tip: Shannon entropy of 5 signed close−open/range bins.

- `s=(close−open)/(high−low)`; strong↓ / mild↓ / flat / mild↑ / strong↑
- `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QcoeFail` / `QcoeClear` / `QcoeBoth`
- ≠ QBRE #894 unsigned body/range H; ≠ QWAE #891 body/wick type H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #894 QBRE (sealing)
- Next: `quote-hl-sequence-entropy-proxy-shock-htf`
