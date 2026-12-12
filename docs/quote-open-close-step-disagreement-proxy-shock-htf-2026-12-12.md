# quote-open-close-step-disagreement-proxy-shock-htf (Q2GB)

Track-2 non-indicator tip: share of bars whose open step and close step have opposite signs.

- Open step = `open[k] − open[k−1]`
- Close step = `close[k] − close[k−1]`
- Hit = 1 when both steps are nonzero and their signs differ
- `series = hit share` over WIN=24
- Modes: `QocsdFail` / `QocsdClear` / `QocsdBoth`
- Opened after #1010 QCIPB ZERO 0/24
- Skipped prior-body containment, range ratio, volume share, and renames of #920–#1010
- ≠ QCIPB #1010; ≠ QRSR #1005; ≠ QLRS #997; ≠ QBCT; ≠ range efficiency
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1010 QCIPB sealed ZERO 0/24 @ `fa2eea3c` (best nonpass proxy ≈0.0216%/day, not admitted)
