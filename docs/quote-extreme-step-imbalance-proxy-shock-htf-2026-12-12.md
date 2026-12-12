# quote-extreme-step-imbalance-proxy-shock-htf (Q2GC)

Track-2 non-indicator tip: median high-step minus low-step magnitude.

- High step = `|high[k] − high[k−1]|`
- Low step = `|low[k] − low[k−1]|`
- `series = median(high step − low step)` over WIN=24
- Modes: `QesiFail` / `QesiClear` / `QesiBoth`
- Opened after #1014 QOCSD ZERO 0/24
- Skipped open/close step-sign share, prior-body containment, range ratio, and renames of #920–#1014
- ≠ QOCSD #1014; ≠ QCIPB #1010; ≠ QRSR #1005; ≠ QLRS #997; ≠ WKI
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1014 QOCSD sealed ZERO 0/24 @ `7bdce1aa` (best nonpass proxy ≈0.0498%/day, not admitted)
- Nearest miss failed n_is<100, not the daily-rate gate
