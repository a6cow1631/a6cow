# holding-horizon-regime-shock-htf — Track2 Q2AL（非指標・持倉）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2al-holding-horizon-regime-shock-htf-a730`（stack on Q2AK／#513）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #510 Supertrend：**PRESCREEN_FAIL**（經典指標目錄完）
- #513 cross-breadth：**ZERO_FAMILY_EXHAUSTED 0／24**

## 機制

- `r=close returns`；`look_s=max(3,look//4)`
- `hhr_raw=std(r,look_s)/std(r,look)−1`（短／長持倉期波動 regime）
- demean → HhrFail／Clear／Both
- ≠ cross-breadth；≠ HistVol 單窗；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`execution-cost-proxy-shock-htf`。
