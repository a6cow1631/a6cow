# quote-close-path-tortuosity-proxy-shock-htf (Q2FI)

Track-2 non-indicator tip: multi-bar close-path waste versus net displacement.

- `path = Σ |close_k − close_{k−1}|` over WIN=24
- `net = |close_i − close_{i−WIN}|`
- `tort = (path − net) / path`, clipped to `[0, 1]`, then demean
- Modes: `QcptFail` / `QcptClear` / `QcptBoth`
- Skipped `quote-wick-probe-depth`: single-bar wick length and wick asymmetry are already sealed in QWAE #891, QWTE #923, and WKI #642
- ≠ QBCT #944 body-center travel; ≠ REP #641 range efficiency; ≠ QVOL Parkinson
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #944 QBCT (sealed ZERO 0/24, best proxy ~0.0193%/d not admitted)
- Next after this class ships: `quote-close-sign-change-rate-proxy-shock-htf`
