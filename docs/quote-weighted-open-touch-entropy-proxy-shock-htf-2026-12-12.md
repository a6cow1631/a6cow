# quote-weighted-open-touch-entropy-proxy-shock-htf (Q2FD)

Track-2 non-indicator tip: Shannon entropy of 5 weighted-open vs prior-range touch bins.

- Weighted open `(high+low+2·open)/4` vs prior high/low/mid: tag high / tag low / tag mid / inside-lower / inside-upper
- `band=0.17·prior_range`; `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QwoteFail` / `QwoteClear` / `QwoteBoth`
- ≠ QWCTE #929 weighted-close vs prior-range touch H; ≠ QTTE #926 typical-price vs prior-range touch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #929 QWCTE (sealed PRESCREEN_FAIL 0/6, best proxy ~0.0210%/d not admitted)
- Next: `quote-ohlc-average-touch-entropy-proxy-shock-htf`
