# quote-update-clustering-proxy-shock-htf (Q2EG)

Track-2 non-indicator tip: adjacent mid-update clustering intensity.

- `mid=(H+L)/2`; `u=1{|Δmid|>ε}`
- `C=sum(u_t·u_{t−1})/(sum(u_t)+ε), WIN=24`
- Modes: `QucFail` / `QucClear` / `QucBoth`
- ≠ QTA #860 touch-half level asym; ≠ BARL #857 unrecovered lag; ≠ QVOL #805 Parkinson vol
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #860 QTA (sealed ZERO_FAMILY_EXHAUSTED)
- Next: `quote-lifetime-skew-proxy-shock-htf`
