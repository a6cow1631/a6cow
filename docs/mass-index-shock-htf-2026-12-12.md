# mass-index-shock-htf — Track2 Q2O

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2o-mass-shock-htf-a730`（stack on Q2N／#486）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `single = EMA9(H−L)`；`double = EMA9(single)`
- `mass_raw = Σ(single/double)` over LOOK
- demean；`mass_z`／`mass_level` → MassFail／Clear／Both
- ≠ Ulcer；≠ CMF；≠ EOM；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`choppiness-index-shock-htf`。
