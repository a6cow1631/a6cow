# quote-volume-skew-proxy-shock-htf (Q2FQ)

Track-2 non-indicator tip: skewness of tick volume inside the window.

- `skew = m3 / m2^(3/2)` of `tick_volume` over WIN=24
- `m2` and `m3` are the window second and third central moments
- `skew = 0` when window variance is ~0
- Modes: `QvskFail` / `QvskClear` / `QvskBoth`
- Opened after #970 QVPR ZERO 0/24
- Skipped volume-per-range, body-range disagreement, agreement, and body-range ratio renames
- ≠ QVPR #970; ≠ Fano burstiness; ≠ volume HHI; ≠ volume entropy; ≠ return quarticity; ≠ QBRD #967
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #970 QVPR sealed ZERO 0/24 @ `4a9f1df2` (best proxy ≈0.1011%/day, not admitted)
