# vortex-shock-htf — Track2 Q2AI

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ai-vortex-shock-htf-a730`（stack on Q2AH／#507）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #505 MOM：**PRESCREEN_FAIL 0／6**
- #506 ADX-DI：**PRESCREEN_FAIL 0／6**
- #507 Aroon：**PRESCREEN_FAIL 0／6**（近失代理 ≈0.1351%/日；唔准入）

## 機制

- `VM+=|high−low_prev|`；`VM−=|low−high_prev|`；`TR=true range`
- `VI+=sum(VM+,look)/sum(TR)`；`VI−=sum(VM−,look)/sum(TR)`
- `vtx_raw=VI+−VI−`；demean → VtxFail／Clear／Both
- ≠ Aroon bars-since；≠ ADX±DI；≠ MOM；≠ ROC；≠ DPO；≠ Fisher／MEANREV；≠ Donchian／Keltner width；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`supertrend-shock-htf`。
