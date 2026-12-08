# a6cost — live cost tree

Authority path:

`C:\workspace\a6cow\lib\a6cost\exness_cost_params_v1.json`

## Status (2026-12-08, Asia/Hong_Kong)

| Item | Value |
|---|---|
| Live file | **PRESENT** (MT5 rebuild + quadrant + demo slip + blockers-clear + metals/indices + closable apply + **CLOSE**) |
| sha256 | `72ec1d04a0b896438fd971793b48c4d0632c57febf7cda0df8c19cb0f2f040a6` |
| Prior | `df27ec68…` (closable apply) → formal CLOSE |
| Sidecar | `exness_cost_params_v1.json.sha256` |
| Release tag | `LIVE_REBUILD_G6_CLOSED` |
| G6 Costs | **CLOSED** (independent Review PASS; g6-auto closable + APPLY_CLOSE; formal CLOSE GO-CAND-01) |
| ENABLE / live AllowSend | **false** |
| Positions / orders | **0 / 0** (this close did not trade) |
| Demo probe orders | **yes** (earlier min-lot; flattened; Standard Demo only) |

## Quadrant (post independent Review)

| Component | Evidence | Gate-ready? |
|---|---|---|
| spread | M1 30d + burn-day CSV + 60s ticks; decontam pack **ACCEPTED** by Review | **Yes** (UTC axis) |
| slippage | Measured 7/7 Standard Demo; Review **PASS** | **Yes** (Demo scope) |
| commission | Standard-only boundary **ACCEPTED**; raw/zero null FAIL_CLOSED | **Yes** (Standard-only) |
| swap | >=3 snapshots + winter needle **ACCEPTED** (rate+clock); accruals/DST PENDING | **Yes** (boundary terms) |

Latest close pack: `provenance\g6_closed_20261208T111953Z.json`  
Human write-up: Project `docs/g6-closed-2026-12-08.md`

## Do not mix pins

| Pin | Role |
|---|---|
| current live file | Authority after G6 CLOSE |
| `df27ec68…` | Pre–CLOSE (closable apply) |
| `bdec946e…` | Pre–closable-apply (metals/indices) |
| `84905f7d…` | WINDOW_OR_MT5_COPY — **not** live |
| `12830b85…` | Lost written live pin — **still MISSING**; not invented |

## Hard lines

- G6 CLOSED ≠ ENABLE ≠ AllowSend ≠ real money
- CLOSE follows APPLY_CLOSE + Review PASS; no fake historical PASS
