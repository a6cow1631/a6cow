# quote-weighted-close-touch-entropy-proxy-shock-htf (Q2FC)

Track-2 non-indicator tip: Shannon entropy of 5 weighted-close vs prior-range touch bins.

- Weighted close `(high+low+2·close)/4` vs prior high/low/mid: tag high / tag low / tag mid / inside-lower / inside-upper
- `band=0.16·prior_range`; `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QwcteFail` / `QwcteClear` / `QwcteBoth`
- ≠ QTTE #926 typical-price vs prior-range touch H; ≠ QWTE #923 wick vs prior-range touch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #926 QTTE (sealed ZERO 0/24, best proxy ~0.0379%/d not admitted)
- Next: `quote-weighted-open-touch-entropy-proxy-shock-htf`
