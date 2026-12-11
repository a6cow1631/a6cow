# cancel-burst-asymmetry-proxy-shock-htf (Q2DZ)

Track-2 non-indicator tip: volume-drop gated upper/lower wick cancel-burst asymmetry.

- on Δ↓V bars: `cu=upper_wick/rng`, `cd=lower_wick/rng`; else 0; `A=mean(cu−cd, WIN=24)`
- Modes: `CbaFail` / `CbaClear` / `CbaBoth`
- ≠ QPI #841 volume-drop × |Δmid|; ≠ VDT #838 range-expansion × volume-drop; ≠ CRR #823 wick/|Δmid|
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #841 QPI (pending local seal)
- Next: `quote-flicker-rate-proxy-shock-htf`
