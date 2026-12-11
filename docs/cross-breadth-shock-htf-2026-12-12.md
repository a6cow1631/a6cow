# cross-breadth-shock-htf — Track2 Q2AK（離目錄・非指標）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ak-cross-breadth-shock-htf-a730`（stack on Q2AJ／#510）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #508 Vortex：**PRESCREEN_FAIL 0／6**（proxy=0）
- #510 Supertrend：**PRESCREEN_FAIL 0／6**（經典指標目錄完）

## 硬切

經典 TA 指標目錄已完。本 tip＝**非指標**跨市資訊源。見 `docs/LEAVE_CLASSIC_INDICATOR_CATALOG_2026-12-12.md`。

## 機制

- Panel peers：EURUSD／GBPUSD／XAUUSD／XAGUSD（互相作 peer；≠ US30／USTEC beta 因子）
- `r_j=close_j[i]/close_j[i−look]−1`；`breadth=mean(sign(r_j))`（≥2 peers）
- demean → CbFail／Clear／Both
- ≠ Supertrend／VTX／AROON／ADX／catalog；≠ cross-beta；≠ dispersion／corr／vol／β／risk-on-off；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`holding-horizon-regime-shock-htf`。
