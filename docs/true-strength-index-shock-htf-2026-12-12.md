# true-strength-index-shock-htf — Track2 Q2Q

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2q-tsi-shock-htf-a730`（stack on Q2P／#488）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `r = close−close_prev`；`TSI = 100 · EMA(EMA(r)) / EMA(EMA(|r|))`
- demean；`tsi_z`／`tsi_level` → TsiFail／Clear／Both
- ≠ CHOP；≠ Mass；≠ Ulcer；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`keltner-width-shock-htf`。
