# historical-volatility-shock-htf — Track2 Q2W

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2w-historical-volatility-shock-htf-a730`（stack on Q2V／#494）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `r=log(close/close_prev)`；`hv_raw=rolling_std(r,look)`
- demean；`hv_z`／`hv_level` → HvFail／Clear／Both
- ≠ ChaikinVol；≠ ATR-pct；≠ Bollinger；≠ Donchian；≠ Keltner；≠ TSI；≠ CHOP；≠ Mass；≠ Ulcer；≠ BAR_PATTERN；≠ MEANREV_STAT
- **Parkinson-volatility SKIP** ≅ QRSRC／HL–log-range（唔開格）

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`rsi-shock-htf`（close-only；≠ HL／log-range）。
