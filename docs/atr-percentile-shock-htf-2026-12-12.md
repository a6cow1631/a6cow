# atr-percentile-shock-htf — Track2 Q2U

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2u-atr-percentile-shock-htf-a730`（stack on Q2T／#492）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `atr=SMA(TR,look)`；`ap_raw=rolling percentile(atr)`；demean → ApFail／Clear／Both
- ≠ Bollinger σ-width；≠ Donchian HH−LL；≠ Keltner ATR/mid；≠ TSI；≠ CHOP；≠ Mass；≠ Ulcer；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`chaikin-volatility-shock-htf`。
