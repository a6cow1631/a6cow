# quote-volume-rise-share-proxy-shock-htf (Q2FX)

Track-2 non-indicator tip: share of window bars whose tick volume rose.

- A rise is `volume[k] > volume[k−1]`; a fall is `volume[k] < volume[k−1]`
- `series = rises / (rises + falls)` over WIN=24
- `series = 0.5` when no bar in the window changes volume
- Modes: `QvrsFail` / `QvrsClear` / `QvrsBoth`
- Opened after #991 QVPS ZERO 0/24
- Skipped volume-peak spacing, peak count, and overlap-volume renames
- ≠ QVPS #991; ≠ peak count; ≠ QOBVS #988; ≠ OVD #646; ≠ UVAC
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #991 QVPS sealed ZERO 0/24 @ `5b790013` (best nonpass proxy ≈0.1274%/day, not admitted)
- After this seal, leave tick-volume-only series (share, spacing, stretch, peak, rise). Next class must use a different mechanism.
