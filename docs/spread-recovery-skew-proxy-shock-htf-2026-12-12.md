# spread-recovery-skew-proxy-shock-htf (Q2ED)

Track-2 non-indicator tip: up-mid vs down-mid spread-recovery skew after widen.

- `mid=(H+L)/2`; `es=H−L`; after widen: `r=max(0,−des)/des_lag`
- up-widen (`dm_lag>0`) → `ru`; down-widen → `rd`; `S=log((mean ru)/(mean rd), WIN=24)`
- Modes: `SrsFail` / `SrsClear` / `SrsBoth`
- ≠ QRA #851 mid-jump resilience; ≠ MRH #848 AR(1) HL; ≠ ESC #817 mean(Δes)
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #851 QRA (sealed PRESCREEN_FAIL)
- Next: `bid-ask-recovery-lag-proxy-shock-htf`
