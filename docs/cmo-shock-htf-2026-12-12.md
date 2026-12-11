# cmo-shock-htf — Track2 Q2AB

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ab-cmo-shock-htf-a730`（stack on Q2AA／#499）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `Su/Sd=sum` of up/down close Δ；`CMO=100·(Su−Sd)/(Su+Sd)`
- demean → CmoFail／Clear／Both
- close-only ≠ TRIX；≠ PPO；≠ MACD；≠ RSI；≠ HL／log-range；≠ HistVol；≠ TSI；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`dpo-shock-htf`。
