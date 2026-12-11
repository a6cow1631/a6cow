# macd-hist-shock-htf — Track2 Q2Y

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2y-macd-hist-shock-htf-a730`（stack on Q2X／#496）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #494 ChaikinVol：**0／24 EXHAUSTED**
- #495 HistVol：**0／24 EXHAUSTED**
- #496 RSI：**PRESCREEN_FAIL 0／6**
- Parkinson：**SKIP ≅ QRSRC**（確認）

## 機制

- `fast=look//2`；`slow=look`；`sig=look//3`；`hist=(EMA_f−EMA_s)−EMA(macd,sig)`
- demean → MacdFail／Clear／Both
- close-only ≠ RSI；≠ HL／log-range；≠ HistVol；≠ Chaikin；≠ TSI；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`ppo-hist-shock-htf`。
