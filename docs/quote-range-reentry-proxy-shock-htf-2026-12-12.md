# quote-range-reentry-proxy-shock-htf (Q2FG)

Track-2 non-indicator tip: rate of closes that reenter a range the prior bar had left.

- Exit: close outside the immediately prior high/low
- Reentry: previous bar exited, and this close is back inside the range that was left
- Rolling reentry rate over WIN=24, then demean
- Modes: `QrreFail` / `QrreClear` / `QrreBoth`
- ≠ QOCMTE #938 OC-mid vs prior-range touch H; ≠ QRTE prior-range high/low retouch H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #938 QOCMTE (sealed PASS_BELOW 2/24, best passer ~0.0476%/d not admitted)
- Next: `quote-close-location-drift-proxy-shock-htf` (close location inside the bar range, not the complement of this reentry event)
