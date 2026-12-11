# adx-di-shock-htf — Track2 Q2AG

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ag-adx-di-shock-htf-a730`（stack on Q2AF／#505）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #503 ROC：**PASS_BELOW 1／24 ≈0.0391%/日（唔升級）**
- #505 MOM：**PRESCREEN_FAIL 0／6**
- #502 Fisher：**CLOSED／SKIP**

## 機制

- Wilder TR／±DM → ±DI；`adx_raw=+DI−(−DI)`；demean → AdxFail／Clear／Both
- 趨勢強度／方向差；≠ MOM 絕對；≠ ROC 百分比；≠ DPO；≠ Fisher／MEANREV；≠ width／vol HL 族；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`aroon-shock-htf`。
