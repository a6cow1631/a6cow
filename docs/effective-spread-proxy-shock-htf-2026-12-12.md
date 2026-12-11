# effective-spread-proxy-shock-htf — Track2 Q2BJ（非指標・有效點差）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bj-effective-spread-proxy-shock-htf-a730`（stack on Q2BI／#615）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #607 PRK/PRP：**PASS_BELOW 1／24 ≈0.0225%/日**
- #612 RSP：**PRESCREEN_FAIL 0／6**
- #615 PID：**PRESCREEN_FAIL 0／6**（claimable flat）

## 機制

- `mid = (H+L)/2`；`es = 2 · |close − mid| / mid`
- `esp = mean(es, look)`；demean → EspFail／Clear／Both
- ≠ RSP；≠ ECP；≠ BAB；≠ SPP；≠ CTT；≠ PID；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ TSD；≠ LDU；≠ FTX；≠ IPP；≠ TAI；≠ DRP；≠ SFP；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`half-spread-resilience-proxy-shock-htf`。
