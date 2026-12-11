# quote-body-touch-entropy-proxy-shock-htf (Q2EZ)

Track-2 non-indicator tip: Shannon entropy of 5 candle-body vs prior-range touch bins.

- Body `[min(open,close), max(open,close)]` vs prior high/low/mid: tag high only / tag low only / straddle mid / lower half / upper half
- `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QbteFail` / `QbteClear` / `QbteBoth`
- ≠ QMTE #916 bar-mid vs prior-range touch H; ≠ QOTE #913 open-vs-prior-range touch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #916 QMTE (sealed ZERO 0/24, best proxy ~0.0472%/d not admitted)
- Next: `quote-wick-touch-entropy-proxy-shock-htf`
