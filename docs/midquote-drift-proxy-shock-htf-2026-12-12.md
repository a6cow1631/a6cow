# midquote-drift-proxy-shock-htf — Track2 Q2BN（非指標・中價漂移）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bn-midquote-drift-proxy-shock-htf-a730`（stack on Q2BM／#634）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #630 LCP：**ZERO 0／24**
- #634 SRS：**ZERO 0／24**（claimable flat）

## 機制

- `mid = (H+L)/2`；`r = (mid − mid_lag) / |mid_lag|`
- `mqd = mean(r, look)`；demean → MqdFail／Clear／Both
- ≠ ESP；≠ SRS；≠ HSR；≠ LCP；≠ BAB；≠ MOM；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ LDU；≠ TAI；≠ TSD；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ IPP；≠ SFP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`quote-slope-proxy-shock-htf`。
