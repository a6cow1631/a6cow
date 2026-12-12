# quote-close-in-prior-body-proxy-shock-htf (Q2GA)

Track-2 non-indicator tip: share of closes that sit strictly inside the prior body.

- Prior body = `[min(open, close), max(open, close)]` of the previous bar
- Hit = 1 when the current close is strictly inside that prior body
- `series = hit share` over WIN=24
- A zero-width prior body is not a hit
- Modes: `QcipbFail` / `QcipbClear` / `QcipbBoth`
- Opened after #1005 QRSR ZERO 0/24
- Skipped range ratio, volume share, late-range share, and renames of #920–#1005
- ≠ QRSR #1005; ≠ QLRS #997; ≠ QPCC #964; ≠ QBCT; ≠ range efficiency
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1005 QRSR sealed ZERO 0/24 @ `34b84efa` (best nonpass proxy ≈0.1058%/day, not admitted)
- Nearest miss failed the IS/OOS ratio, not the daily-rate gate
