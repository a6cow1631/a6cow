# bid-ask-bounce-proxy-shock-htf — Track2 Q2AN（非指標・微結構）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2an-bid-ask-bounce-proxy-shock-htf-a730`（stack on Q2AM／#521）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #513 cross-breadth：**ZERO 0／24**
- #517 HHR：**PRESCREEN_FAIL 0／6**
- #521 ECP：**ZERO 0／24**

## 機制

- `r = close returns`；窗內 `cov = Cov(r_t, r_{t−1})`
- `bab_raw = 2·sqrt(max(−cov, 0))`（Roll 有效價差／bounce 代理；cov≥0 → 0）
- demean → BabFail／Clear／Both
- ≠ ECP；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`quote-staleness-proxy-shock-htf`。
