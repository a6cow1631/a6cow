# ppo-hist-shock-htf — Track2 Q2Z

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2z-ppo-hist-shock-htf-a730`（stack on Q2Y／#497）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `ppo=100·(EMA_f−EMA_s)/EMA_s`；`hist=ppo−EMA(ppo,sig)`
- demean → PpoFail／Clear／Both
- close-only ≠ MACD abs-hist；≠ RSI；≠ HL／log-range；≠ HistVol；≠ Chaikin；≠ TSI；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`trix-shock-htf`。
