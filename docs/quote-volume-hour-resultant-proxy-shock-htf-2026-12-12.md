# quote-volume-hour-resultant-proxy-shock-htf (Q2FR)

Track-2 non-indicator tip: how tightly tick volume clusters on the UTC clock.

- `hour` = UTC hour of the bar timestamp
- `theta = 2*pi*hour/24`
- `C = sum(V*cos(theta))/sum(V)`; `S = sum(V*sin(theta))/sum(V)`
- `R = sqrt(C*C + S*S)` over WIN=24, in `[0, 1]`, then demean
- Modes: `QvhrFail` / `QvhrClear` / `QvhrBoth`
- Opened after #972 QVSK PASS_BELOW_0P61 2/24
- Skipped volume skew, kurtosis, and volume-dispersion renames
- ≠ QVSK #972; ≠ Fano; ≠ calendar month/weekday/holiday; ≠ volume HHI; ≠ session fragmentation of |return| by hour
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #972 QVSK sealed PASS_BELOW_0P61 2/24 @ `ff003591` (best passer ≈0.0291%/day, not admitted)
- After this seal, do not chain another clock-hour volume rename
