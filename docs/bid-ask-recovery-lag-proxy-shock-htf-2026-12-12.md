# bid-ask-recovery-lag-proxy-shock-htf (Q2EE)

Track-2 non-indicator tip: ask vs bid half-range recovery-lag residue.

- `c=close`; `bh=max(0,c−L)`; `ah=max(0,H−c)`
- after side widen: `λ=max(0, d_lag+d)/d_lag` (unrecovered fraction)
- `L=log((mean λa)/(mean λb), WIN=24)`
- Modes: `BarlFail` / `BarlClear` / `BarlBoth`
- ≠ SRS #854 mid-dir full-range recovery skew; ≠ QRA #851 mid-jump resilience; ≠ ESC #817 mean(Δes)
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #854 SRS (sealed PASS_BELOW)
- Next: `quote-touch-asymmetry-proxy-shock-htf`
