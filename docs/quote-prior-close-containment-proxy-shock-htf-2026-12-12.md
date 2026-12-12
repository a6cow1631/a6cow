# quote-prior-close-containment-proxy-shock-htf (Q2FN)

Track-2 non-indicator tip: whether the current bar still covers the prior close.

- `contained = 1` if `low ≤ prior close ≤ high`, else `0`
- `rate = mean(contained)` over WIN=24, in `[0, 1]`, then demean
- Modes: `QpccFail` / `QpccClear` / `QpccBoth`
- Skipped range-change volume share, prior-range occupation, and boundary renames
- Skipped close-path statistics of the sealed close series
- ≠ QRCVS #962; ≠ QPROS #958; ≠ QRBE #954; ≠ OVD #646; ≠ QGFA #876 gap-fill fraction; ≠ QRRE #942; ≠ QCSC #951; ≠ QCPT #948
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #962 QRCVS (sealed ZERO 0/24, best proxy ~0.0748%/d not admitted)
- Next class is chosen at seal. Do not chain range-change volume, occupation, boundary, or another close-path statistic.
