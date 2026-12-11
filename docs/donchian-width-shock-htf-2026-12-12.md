# donchian-width-shock-htf — Track2 Q2S

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2s-donchian-width-shock-htf-a730`（stack on Q2R／#490）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `HH=max(high,look)`；`LL=min(low,look)`；`don_raw=(HH−LL)/((HH+LL)/2+ε)`
- demean；`don_z`／`don_level` → DonFail／Clear／Both
- ≠ Keltner ATR/EMA；≠ TSI；≠ CHOP；≠ Mass；≠ Ulcer；≠ Bollinger σ；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`bollinger-width-shock-htf`。
