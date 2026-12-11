# ease-of-movement-shock-htf — Track2 Q2L

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2l-eom-shock-htf-a730`（stack on Q2K／#477）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #475 IES：**PRESCREEN_FAIL 0／6**
- #477 FI：**PRESCREEN_FAIL 0／6**

## 機制（密封前鎖死）

- `mid = (H+L)/2`；`eom_raw = (mid−mid_prev)·(H−L)/(V+ε)`
- demean；`eom_z`／`eom_level` → EomFail／Clear／Both
- ≠ FI（r·V）；≠ IES；≠ CLV；≠ BAR_PATTERN／BAR_OHLC_GEOM；≠ MEANREV_STAT；≠ SESSION_RANGE

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`chaikin-money-flow-shock-htf`。
