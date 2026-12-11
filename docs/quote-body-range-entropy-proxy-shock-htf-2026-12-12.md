# quote-body-range-entropy-proxy-shock-htf (Q2ER)

Track-2 non-indicator tip: Shannon entropy of 4 body/range ratio bins.

- `br=|close−open|/(high−low)`; tiny / small / medium / large
- `H=−Σ p_b log(p_b) / log(4)` over WIN=24
- Modes: `QbreFail` / `QbreClear` / `QbreBoth`
- ≠ QWAE #891 body/wick type H; ≠ QRPE #888 open-loc H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #891 QWAE (sealing)
- Next: `quote-close-open-entropy-proxy-shock-htf`
