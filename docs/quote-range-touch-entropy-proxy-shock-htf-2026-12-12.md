# quote-range-touch-entropy-proxy-shock-htf (Q2EV)

Track-2 non-indicator tip: Shannon entropy of 5 prior-range retouch bins.

- Near if `|extreme[i]−extreme[i−1]| ≤ 0.15·prior_range`; high-only / low-only / both / neither / exact-graze
- `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QrteFail` / `QrteClear` / `QrteBoth`
- ≠ QOCP #902 open→close path H; ≠ QHLSE #899 Δhigh/Δlow sign-sequence H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #902 QOCP (sealing)
- Next: `quote-close-touch-entropy-proxy-shock-htf`
- Pre-stage only — do not open PR until #902 seals
