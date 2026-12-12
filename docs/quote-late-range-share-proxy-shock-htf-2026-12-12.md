# quote-late-range-share-proxy-shock-htf (Q2FY)

Track-2 non-indicator tip: share of window high-low range on the newer half.

- Bar range = `high − low`
- Split WIN=24 into an older half and a newer half
- `series = newer-half range sum / window range sum`
- `series = 0.5` when window range is ~0
- Modes: `QlrsFail` / `QlrsClear` / `QlrsBoth`
- Opened after #994 QVRS ZERO 0/24
- Skipped volume share, spacing, stretch, peak, rise, skew, and hour-resultant
- ≠ QVRS #994; ≠ QVPS #991; ≠ QRCVS; ≠ RNGAC; ≠ range efficiency
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #994 QVRS sealed ZERO 0/24 @ `dfd694f4` (best nonpass proxy ≈0.0128%/day, not admitted)
