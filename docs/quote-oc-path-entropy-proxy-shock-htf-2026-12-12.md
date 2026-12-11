# quote-oc-path-entropy-proxy-shock-htf (Q2EU)

Track-2 non-indicator tip: Shannon entropy of 5 open→close path bins.

- Joint open/close terciles in range: rise-through / fall-through / hold-mid / stay-low / other
- `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QocpFail` / `QocpClear` / `QocpBoth`
- ≠ QHLSE #899 Δhigh/Δlow sequence H; ≠ QCOE #896 signed close−open/range H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #899 QHLSE (sealed PASS_BELOW 1/24, ~0.0149%/d not admitted)
- Next: `quote-range-touch-entropy-proxy-shock-htf`
