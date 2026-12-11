# bollinger-width-shock-htf — Track2 Q2T

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2t-bollinger-width-shock-htf-a730`（stack on Q2S／#491）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #490 Keltner：**PRESCREEN_FAIL 0／6**
- #491 Donchian：**ZERO_FAMILY_EXHAUSTED 0／24**

## 機制

- `mid=SMA(close)`；`σ=rolling_std(close)`；`bbw_raw=4·σ/(mid+ε)`（k=2 鎖死）
- demean；`bbw_z`／`bbw_level` → BbwFail／Clear／Both
- ≠ Donchian HH−LL；≠ Keltner ATR/EMA；≠ TSI；≠ CHOP；≠ Mass；≠ Ulcer；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`atr-percentile-shock-htf`。
