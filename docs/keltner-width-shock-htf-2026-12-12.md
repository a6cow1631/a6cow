# keltner-width-shock-htf — Track2 Q2R

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2r-keltner-width-shock-htf-a730`（stack on Q2Q／#489）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `mid=EMA(close)`；`atr=SMA(TR)`；`kel_raw=2·atr/(mid+ε)`
- demean；`kel_z`／`kel_level` → KelFail／Clear／Both
- ≠ TSI；≠ CHOP；≠ Mass；≠ Ulcer；≠ Donchian HH−LL；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`donchian-width-shock-htf`。
