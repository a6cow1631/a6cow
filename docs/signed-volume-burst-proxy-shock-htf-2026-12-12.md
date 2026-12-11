# signed-volume-burst-proxy-shock-htf (Q2DJ)

Track-2 non-indicator tip: short/long **signed** tick-volume burst.

- `s = sign(close−open)·V` (flat → tick-rule on Δclose)
- `B = mean(s, 6) / mean(|s|, 24)` (causal)
- Modes: `SvburstFail` / `SvburstClear` / `SvburstBoth`
- ≠ #785 RELVB (unsigned short/long V); ≠ ×vol crosscorr family; ≠ OPENING_GAP
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #785 RELVB PRESCREEN_FAIL 0/6 (`f654ad87`)
- Next: `volume-concentration-proxy-shock-htf`
