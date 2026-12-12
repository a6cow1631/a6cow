# quote-body-range-lag-corr-proxy-shock-htf (Q2FS)

Track-2 non-indicator tip: lag-1 correlation of bar range with the prior body.

- `body = |close − open|`; `range = high − low`
- `rho = corr(range[k], body[k−1])` over WIN=24
- `rho = 0` when either series has ~0 variance
- Modes: `QbrlFail` / `QbrlClear` / `QbrlBoth`
- Opened after #975 QVHR ZERO 0/24
- Skipped volume-hour resultant and other clock-hour volume renames
- ≠ QVHR #975; ≠ IES hour-volume entropy; ≠ QBRD #967 disagreement rate; ≠ body-range ratio; ≠ MRC mid-return × range lag
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #975 QVHR sealed ZERO 0/24 @ `e0587469` (best proxy ≈0.0249%/day, not admitted)
