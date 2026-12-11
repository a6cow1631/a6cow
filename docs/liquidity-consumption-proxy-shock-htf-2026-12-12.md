# liquidity-consumption-proxy-shock-htf — Track2 Q2BL（非指標・流動性消耗）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bl-liquidity-consumption-proxy-shock-htf-a730`（stack on Q2BK／#626）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #620 ESP：**ZERO 0／24**
- #626 HSR：**PASS_BELOW 2／24 ≈0.0448%/d**（claimable flat）

## 機制

- `cons = |close−open| / (H−L)`（body 佔 range＝流動性消耗分數）
- `lcp = mean(cons, look)`；demean → LcpFail／Clear／Both
- ≠ HSR；≠ ESP；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ LDU；≠ TAI；≠ TSD；≠ CTT；≠ ECP；≠ BAB；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ IPP；≠ SFP；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`spread-reversion-speed-proxy-shock-htf`。
