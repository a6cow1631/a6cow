# quote-range-step-ratio-proxy-shock-htf (Q2FZ)

Track-2 non-indicator tip: median capped range step ratio.

- Bar range = `high − low`
- `step = min(range[k] / max(range[k−1], ε), 4)`
- `series = median step` over WIN=24
- `series = 1` when no finite step sits inside the window
- Modes: `QrsrFail` / `QrsrClear` / `QrsrBoth`
- Opened after #997 QLRS ZERO 0/24
- Skipped volume share, late-range share, and renames of #920–#997
- ≠ QLRS #997; ≠ QVRS #994; ≠ RNGAC; ≠ QRCVS; ≠ range efficiency
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #997 QLRS sealed ZERO 0/24 @ `81fcc322` (best nonpass proxy ≈0.0412%/day, not admitted)
- QLRS stayed distinct from QVRS on H1: EURUSD corr 0.052190 / mean abs 0.110285; XAUUSD corr 0.068564 / mean abs 0.087020
