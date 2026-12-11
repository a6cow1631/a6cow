# effective-spread-change-proxy-shock-htf (Q2DQ)

Track-2 non-indicator tip: change in contemporaneous effective spread.

- `mid=(H+L)/2`; `es=2·|close−mid|/mid`; `E=mean(Δes, WIN=24)`
- Modes: `EscFail` / `EscClear` / `EscBoth`
- ≠ ESP #620 level; ≠ ETK #691 Holden effective-tick; ≠ Roll/CSP/RCV; ≠ LSC
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #813 LSC PRESCREEN_FAIL 0/6 (`ad38f947`)
- Next: `quote-revision-asymmetry-proxy-shock-htf`
