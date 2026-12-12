# quote-extreme-bar-volume-share-proxy-shock-htf (Q2FT)

Track-2 non-indicator tip: share of window tick volume on the bars that set the window high or the window low.

- A bar counts when its high equals the window high or its low equals the window low
- A bar that sets both extremes counts once
- `share = extreme-bar volume / window volume` over WIN=24
- `share = 0` when window volume is ~0
- Modes: `QebvsFail` / `QebvsClear` / `QebvsBoth`
- Opened after #978 QBRL ZERO 0/24
- Skipped body-range lag, body-range geometry, and clock-hour volume renames
- ≠ QBRL #978; ≠ QVHR #975; ≠ IES hour-volume entropy; ≠ VCONC; ≠ QRCVS #962; ≠ body-range ratio
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #978 QBRL sealed ZERO 0/24 @ `09559e98` (best proxy ≈0.0332%/day, not admitted)
