# spread-reversion-speed-proxy-shock-htf — Track2 Q2BM（非指標・點差回歸速度）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bm-spread-reversion-speed-proxy-shock-htf-a730`（stack on Q2BL／#630）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #626 HSR：**PASS_BELOW 2／24 ≈0.0448%/d**
- #630 LCP：**ZERO 0／24**（claimable flat）

## 機制

- `hs = (H−L)/|close|`；`mu = mean(hs, look)`
- if `hs_lag > mu_lag`: `speed = max(0, hs_lag − hs) / hs_lag` else 0
- `srs = mean(speed, look)`；demean → SrsFail／Clear／Both
- ≠ HSR；≠ LCP；≠ ESP；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ LDU；≠ TAI；≠ TSD；≠ CTT；≠ ECP；≠ BAB；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ IPP；≠ SFP；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`midquote-drift-proxy-shock-htf`。
