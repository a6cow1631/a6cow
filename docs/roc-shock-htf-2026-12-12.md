# roc-shock-htf — Track2 Q2AE

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ae-roc-shock-htf-a730`（stack on Q2AC／#501）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #499 TRIX：**PASS_BELOW 1／24 ≈0.0805%/日（唔升級）**
- #500 CMO：**PRESCREEN_FAIL 0／6**
- #501 DPO：**PRESCREEN_FAIL 0／6**
- #502 Fisher：**CLOSED**（track1 已 BOUNDARY／MEANREV；唔開）

## 機制

- `roc_raw[i]=(close[i]−close[i−look])/close[i−look]`（經典 Rate of Change；close-only 動量）
- demean → RocFail／Clear／Both
- ≠ DPO；≠ Fisher／MEANREV／BOUNDARY；≠ CMO；≠ TRIX；≠ PPO；≠ MACD；≠ RSI；≠ HL／log-range；≠ HistVol；≠ TSI；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`momentum-shock-htf`。
