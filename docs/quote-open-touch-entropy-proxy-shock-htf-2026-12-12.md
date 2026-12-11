# quote-open-touch-entropy-proxy-shock-htf (Q2EX)

Track-2 non-indicator tip: Shannon entropy of 5 open-vs-prior-range touch bins.

- Open vs prior high/low/mid: tag high / tag low / tag mid / inside-lower / inside-upper
- `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QoteFail` / `QoteClear` / `QoteBoth`
- ≠ QCTE #909 close-vs-prior-range touch H; ≠ QRTE #906 prior-range extreme-retouch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #909 QCTE (sealed ZERO 0/24, best proxy ~0.0341%/d not admitted)
- Next: `quote-mid-touch-entropy-proxy-shock-htf`
