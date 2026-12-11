# mid-quote-jump-intensity-proxy-shock-htf (Q2DO)

Track-2 non-indicator tip: intensity of large midquote jumps.

- `mid=(H+L)/2`; `dm=Δmid`; `jump=1{|dm|≥K·mean(|dm|,WIN)}`; `J=mean(jump,WIN=24)`; `K=2.0`
- Modes: `MqjiFail` / `MqjiClear` / `MqjiBoth`
- **SKIP** trade-sign-persistence (≅ TSA #709 / SFL)
- ≠ #805 QVOL Parkinson; ≠ MQD midquote drift; ≠ #801 TICKAI; ≠ #797 VENT; ≠ volume-burst
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #805 QVOL PRESCREEN_FAIL 0/6 (`843e79a6`)
- Next: `lot-size-clustering-proxy-shock-htf`
