# quote-ohlc-average-touch-entropy-proxy-shock-htf (Q2FE)

Track-2 non-indicator tip: Shannon entropy of 5 OHLC-average vs prior-range touch bins.

- OHLC average `(open+high+low+close)/4` vs prior high/low/mid: tag high / tag low / tag mid / inside-lower / inside-upper
- `band=0.18·prior_range`; `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QoateFail` / `QoateClear` / `QoateBoth`
- ≠ QWOTE #931 weighted-open vs prior-range touch H; ≠ QWCTE #929 weighted-close vs prior-range touch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #931 QWOTE (sealed ZERO 0/24, best proxy ~0.0963%/d not admitted)
- Next: `quote-oc-mid-touch-entropy-proxy-shock-htf` only if the touch event is the open-close midpoint, then leave OHLC-average touch-entropy renames
