# close-location-value-shock-htf — Track2 Q2I

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2i-clvs-shock-htf-a730`（stack on Q2H／#471）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `clv = (2·close − high − low) / (high − low + ε)`
- demean；`clvs_z`／`clvs_level` → ClvsFail／Clear／Both
- ≠ LNHP handoff VW flow；≠ SOI；≠ TRVA；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ BAR_OHLC_GEOM enum

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`intraday-entropy-shock-htf`。
