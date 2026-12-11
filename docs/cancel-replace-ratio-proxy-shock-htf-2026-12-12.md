# cancel-replace-ratio-proxy-shock-htf (Q2DS)

Track-2 non-indicator tip: OHLC cancel/replace ratio proxy.

- `wick=max((H−L)−|C−O|,0)`; `repl=|Δmid|`; `R=mean(wick/max(repl,ε·|mid|), WIN=24)`
- Modes: `CrrFail` / `CrrClear` / `CrrBoth`
- ≠ QRA #820; ≠ ESC #817; ≠ CTT cancel-share; ≠ QRI
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #820 QRA ZERO_FAMILY_EXHAUSTED 0/24 (`991e5fae`)
- Next: `depth-replenish-speed-proxy-shock-htf`
