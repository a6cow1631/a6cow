# execution-cost-proxy-shock-htf — Track2 Q2AM（非指標・執行）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2am-execution-cost-proxy-shock-htf-a730`（stack on Q2AL／#517）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #513 cross-breadth：**ZERO 0／24**
- #517 holding-horizon-regime：**PRESCREEN_FAIL 0／6**

## 機制

- `ecp_bar = (high−low) / max(|Δclose|, sig·|close|)`（單位淨位移所付相對區間＝摩擦／成本代理）
- demean → EcpFail／Clear／Both
- ≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`bid-ask-bounce-proxy-shock-htf`。
