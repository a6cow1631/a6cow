# quote-wick-touch-entropy-proxy-shock-htf (Q2FA)

Track-2 non-indicator tip: Shannon entropy of 5 wick vs prior-range touch bins.

- Upper wick `[max(open,close), high]` and lower wick `[low, min(open,close)]` vs prior high/low/mid
- Body contact does not count as a wick touch
- Bins: upper-wick tags prior high only / lower-wick tags prior low only / both / wick tags prior mid only / no wick touch
- `band=0.14·prior_range`; `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QwteFail` / `QwteClear` / `QwteBoth`
- ≠ QBTE #920 candle-body vs prior-range touch H; ≠ QMTE #916 bar-mid vs prior-range touch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #920 QBTE (sealed ZERO 0/24, best proxy ~0.0514%/d not admitted)
- Next: `quote-typical-touch-entropy-proxy-shock-htf`
