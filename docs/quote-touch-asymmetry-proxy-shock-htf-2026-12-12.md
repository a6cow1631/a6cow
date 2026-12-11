# quote-touch-asymmetry-proxy-shock-htf (Q2EF)

Track-2 non-indicator tip: ask vs bid touch-half level asymmetry.

- `c=close`; `bh=max(0,c−L)`; `ah=max(0,H−c)`
- `T=log((mean ah)/(mean bh), WIN=24)` (level, not recovery-lag)
- Modes: `QtaFail` / `QtaClear` / `QtaBoth`
- ≠ BARL #857 unrecovered lag; ≠ SRS #854 mid-dir recovery skew; ≠ QRA #851 mid-jump resilience
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #857 BARL (sealed PASS_BELOW)
- Next: `quote-update-clustering-proxy-shock-htf`
