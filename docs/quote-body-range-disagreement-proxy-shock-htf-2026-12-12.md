# quote-body-range-disagreement-proxy-shock-htf (Q2FO)

Track-2 non-indicator tip: whether body size and range change in opposite directions.

- `range = high − low`; `body = |close − open|`
- `disagree = 1` if range and body change in opposite directions, else `0`
- A zero change on either side is not a disagreement
- `rate = mean(disagree)` over WIN=24, in `[0, 1]`, then demean
- Modes: `QbrdFail` / `QbrdClear` / `QbrdBoth`
- Opened after #964 QPCC PRESCREEN_FAIL 0/6
- Skipped prior-close containment, range-cover, occupation, and boundary renames
- ≠ QPCC #964; ≠ QRCVS #962; ≠ QPROS #958; ≠ QRBE #954; ≠ QBRE #894 body-range entropy; ≠ QCSC #951; ≠ QCPT #948
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #964 QPCC sealed PRESCREEN_FAIL 0/6 @ `0ba54d79` (best proxy ≈0.0521%/day, not admitted)
