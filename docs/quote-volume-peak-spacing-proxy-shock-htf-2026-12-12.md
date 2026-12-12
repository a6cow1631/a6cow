# quote-volume-peak-spacing-proxy-shock-htf (Q2FW)

Track-2 non-indicator tip: bars since the last confirmed tick-volume peak.

- A confirmed peak at bar `k` needs `volume[k] > volume[k−1]` and `volume[k] >= volume[k+1]`
- Confirmation uses the next bar, so the series is causal
- `series = bars since the latest confirmed peak / WIN` over WIN=24
- `series = 1` when no confirmed peak sits inside the window
- Modes: `QvpsFail` / `QvpsClear` / `QvpsBoth`
- Opened after #988 QOBVS PRESCREEN_FAIL 0/6
- Skipped overlap-bar volume share and OVD renames
- ≠ QOBVS #988; ≠ OVD #646; ≠ QVRB #984; ≠ RELVB #785; ≠ Fano volume burstiness
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #988 QOBVS sealed PRESCREEN_FAIL 0/6 @ `529bf470` (best proxy ≈0.0061%/day, not admitted)
