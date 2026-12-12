# quote-oc-mid-touch-entropy-proxy-shock-htf (Q2FF)

Track-2 non-indicator tip: Shannon entropy of 5 open-close midpoint vs prior-range touch bins.

- OC midpoint `(open+close)/2` vs prior high/low/mid: tag high / tag low / tag mid / inside-lower / inside-upper
- Touch event is the body center, not an OHLC average and not bar mid `(high+low)/2`
- `band=0.19·prior_range`; `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QocmteFail` / `QocmteClear` / `QocmteBoth`
- ≠ QOATE #934 OHLC-average vs prior-range touch H; ≠ QMTE bar-mid touch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #934 QOATE (sealed PRESCREEN_FAIL 0/6, best proxy ~0.0484%/d not admitted)
- Next: leave OHLC touch-entropy renames; open `quote-range-reentry-proxy-shock-htf` after this seal
