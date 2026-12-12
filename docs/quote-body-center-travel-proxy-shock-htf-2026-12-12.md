# quote-body-center-travel-proxy-shock-htf (Q2FH)

Track-2 non-indicator tip: unsigned travel of the open-close body center.

- Body center `(open+close)/2`
- `travel = |bc_i − bc_{i−1}| / prior_range`
- Rolling mean over WIN=24, then demean
- Modes: `QbctFail` / `QbctClear` / `QbctBoth`
- Skipped `quote-close-location-drift`: close location `(close−low)/(high−low)` is already sealed in QSHE #885, CLVOLC #780, and QOCP #902
- ≠ QRRE #942 reentry rate; ≠ QOCP #902 open/close path H; ≠ MQD #636 bar-mid drift
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #942 QRRE (sealed PRESCREEN_FAIL 0/6, best proxy ~0.0057%/d not admitted)
- Next after this class ships: `quote-wick-probe-depth-proxy-shock-htf`
