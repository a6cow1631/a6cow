# quote-typical-touch-entropy-proxy-shock-htf (Q2FB)

Track-2 non-indicator tip: Shannon entropy of 5 typical-price vs prior-range touch bins.

- Typical price `(high+low+close)/3` vs prior high/low/mid: tag high / tag low / tag mid / inside-lower / inside-upper
- `band=0.15·prior_range`; `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QtteFail` / `QtteClear` / `QtteBoth`
- ≠ QWTE #923 wick vs prior-range touch H; ≠ QBTE #920 candle-body vs prior-range touch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #923 QWTE (sealed ZERO 0/24, best proxy ~0.1221%/d not admitted)
- Next: `quote-weighted-close-touch-entropy-proxy-shock-htf`
