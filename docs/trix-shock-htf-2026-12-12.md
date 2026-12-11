# trix-shock-htf — Track2 Q2AA

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2aa-trix-shock-htf-a730`（stack on Q2Z／#498）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #497 MACD-hist：**PASS_BELOW 2／24 ≈0.055%/日（唔升級）**
- #498 PPO：本機密封中
- Parkinson：**SKIP ≅ QRSRC**

## 機制

- `tema=EMA³(close,look)`；`trix_raw=100·(tema/tema_prev−1)`
- demean → TrixFail／Clear／Both
- close-only ≠ PPO；≠ MACD；≠ RSI；≠ HL／log-range；≠ HistVol；≠ Chaikin；≠ TSI；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`cmo-shock-htf`。
