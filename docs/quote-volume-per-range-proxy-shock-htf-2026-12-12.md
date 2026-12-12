# quote-volume-per-range-proxy-shock-htf (Q2FP)

Track-2 non-indicator tip: tick volume per unit of bar range.

- `intensity = tick_volume / max(high − low, SIG_FLOOR)`
- `level = mean(intensity)` over WIN=24, then demean
- Modes: `QvprFail` / `QvprClear` / `QvprBoth`
- Opened after #967 QBRD PRESCREEN_FAIL 0/6
- Skipped body-range disagreement, agreement, and body-range ratio renames
- ≠ QBRD #967; ≠ QBRE #894; ≠ QRCVS #962; ≠ range-vol crosscorr; ≠ Amihud; ≠ IPP signed body-volume share
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #967 QBRD sealed PRESCREEN_FAIL 0/6 @ `50d99b04` (best proxy ≈0.1159%/day, not admitted)
