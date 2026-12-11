# chaikin-volatility-shock-htf — Track2 Q2V

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2v-chaikin-volatility-shock-htf-a730`（stack on Q2U／#493）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #492 BBW：**PRESCREEN_FAIL 0／6**
- #493 ATR-pct：**ZERO_FAMILY_EXHAUSTED 0／24**

## 機制

- `ema_hl=EMA(high−low)`；`cv_raw=100·(ema_hl/ema_hl[look]−1)`
- demean；`cv_z`／`cv_level` → CvFail／Clear／Both
- ≠ ATR-percentile；≠ Bollinger；≠ Donchian；≠ Keltner；≠ HistVol；≠ TSI；≠ CHOP；≠ Mass；≠ Ulcer；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`historical-volatility-shock-htf`。
