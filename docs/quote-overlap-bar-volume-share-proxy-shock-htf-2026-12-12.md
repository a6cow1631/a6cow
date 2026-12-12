# quote-overlap-bar-volume-share-proxy-shock-htf (Q2FV)

Track-2 non-indicator tip: share of window tick volume on bars that overlap the prior bar.

- A bar overlaps when its high is at or above the prior low and its low is at or below the prior high
- `share = overlap-bar volume / window volume` over WIN=24
- `share = 0` when window volume is ~0
- Modes: `QobvsFail` / `QobvsClear` / `QobvsBoth`
- Opened after #984 QVRB ZERO 0/24
- Skipped above-median volume stretch, recovery-bars, and relative-volume renames
- ≠ QVRB #984; ≠ RELVB #785; ≠ RVOL thrust; ≠ OVD #646 overlap size; ≠ QEBVS #981
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #984 QVRB sealed ZERO 0/24 @ `50215cb2` (best nonpass proxy ≈0.1996%/day, IS≪OOS, not admitted)
