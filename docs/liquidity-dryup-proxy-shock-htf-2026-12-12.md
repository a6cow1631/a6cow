# liquidity-dryup-proxy-shock-htf — Track2 Q2AQ（非指標・流動性）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2aq-liquidity-dryup-proxy-shock-htf-a730`（stack on Q2AP／#530）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #521 ECP：**ZERO 0／24**
- #525 BAB：**PRESCREEN_FAIL 0／6**
- #528 QSP：**PRESCREEN_FAIL 0／6**
- #530 ASP：**ZERO 0／24**

## 機制

- `r = close returns`；`amihud = |r| / max(tick_volume, 1)`
- `ldu_raw = mean(amihud, look)`（Amihud 式乾涸／衝擊代理）
- demean → LduFail／Clear／Both
- ≠ ASP；≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`inventory-pressure-proxy-shock-htf`。
