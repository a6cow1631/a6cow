# quote-close-step-concentration-proxy-shock-htf (Q2FJ)

Track-2 non-indicator tip: how unevenly the close path is spent across bars.

- `path = Σ |close_k − close_{k−1}|` over WIN=24
- `share_k = |Δclose_k| / path`
- `conc = Σ share_k²`, clipped to `[0, 1]`, then demean
- Flat path maps to `1/WIN`
- Modes: `QcscFail` / `QcscClear` / `QcscBoth`
- Skipped `quote-close-sign-change-rate`: the flip rate equals `(1 − ρ)/2` where `ρ` is lag-1 close-sign autocorrelation. That is the same object as trade-sign autocorrelation TSA #709 and sits on the paused MEANREV_STAT / return-sign stack (RAC #741).
- ≠ QCPT #948 close-path tortuosity; ≠ VCONC #794 volume Herfindahl; ≠ QBCT #944; ≠ REP #641
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #948 QCPT (sealed PRESCREEN_FAIL 0/6, best proxy ~0.1386%/d not admitted)
- Next after this class ships: `quote-close-excursion-balance-proxy-shock-htf`
