# quote-staleness-proxy-shock-htf — Track2 Q2AO（非指標・報價）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ao-quote-staleness-proxy-shock-htf-a730`（stack on Q2AN／#525）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #521 ECP：**ZERO 0／24**
- #525 BAB：**PRESCREEN_FAIL 0／6**

## 機制

- `stale[i]=1` if `|Δclose| < sig·|close|`（平坦報價／無刷新）
- `qsp_raw = mean(stale, look)`（窗內陳舊率）
- demean → QspFail／Clear／Both
- ≠ BAB；≠ ECP；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`adverse-selection-proxy-shock-htf`。
