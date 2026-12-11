# momentum-shock-htf — Track2 Q2AF

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2af-momentum-shock-htf-a730`（stack on Q2AE／#503）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #501 DPO：**PRESCREEN_FAIL 0／6**
- #502 Fisher：**CLOSED／SKIP**（track1 BOUNDARY／MEANREV）
- #503 ROC：**PASS_BELOW 1／24 ≈0.0391%/日（唔升級）**

## 機制

- `mom_raw[i]=close[i]−close[i−look]`（絕對 n-period Momentum；**≠ ROC 百分比**）
- demean → MomFail／Clear／Both
- ≠ ROC；≠ DPO；≠ Fisher／MEANREV；≠ CMO；≠ TRIX；≠ PPO；≠ MACD；≠ RSI；≠ HL／log-range；≠ HistVol；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`adx-di-shock-htf`。
