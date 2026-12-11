# quote-flicker-rate-proxy-shock-htf (Q2EA)

Track-2 non-indicator tip: mid-revision sign-flip flicker rate.

- `mid=(H+L)/2`; `flicker=|Δmid|/|mid|` when `Δmid·Δmid_lag<0` else 0; `F=mean(flicker, WIN=24)`
- Modes: `QfrFail` / `QfrClear` / `QfrBoth`
- ≠ CBA #843 Δ↓V-gated wick cancel-burst asymmetry; ≠ QPI #841 volume-drop × |Δmid|; ≠ QVOL #805 Parkinson
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #843 CBA (pending local seal)
- Next: `mid-reversion-half-life-proxy-shock-htf`
