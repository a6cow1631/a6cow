# rsi-shock-htf — Track2 Q2X

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2x-rsi-shock-htf-a730`（stack on Q2W／#495）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 隊列改道

- **Parkinson-volatility SKIP** ≅ QRSRC／HL–log-range → **唔開格**
- 改非 HL／log-range 層：close-only Wilder RSI

## 機制

- Wilder `RSI(close,look)`；demean → RsiFail／Clear／Both
- ≠ HistVol；≠ ChaikinVol；≠ TSI；≠ HL／log-range；≠ Parkinson≅QRSRC；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機密封 #494／#495 後再封本 tip**。下一＝`macd-hist-shock-htf`。
