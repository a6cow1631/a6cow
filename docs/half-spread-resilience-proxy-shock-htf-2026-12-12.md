# half-spread-resilience-proxy-shock-htf — Track2 Q2BK（非指標・半點差韌性）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bk-half-spread-resilience-proxy-shock-htf-a730`（stack on Q2BJ／#620）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #612 RSP：**PRESCREEN_FAIL 0／6**
- #615 PID：**PRESCREEN_FAIL 0／6**
- #620 ESP：**ZERO 0／24**（claimable flat）

## 機制

- `hs = (H−L)/(2·close)`；`widen = hs_lag − hs_lag2`
- `rec = max(0, −Δhs) / widen` if `widen>0` else 0
- `hsr = mean(rec, look)`；demean → HsrFail／Clear／Both
- ≠ ESP；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ ECP；≠ BAB；≠ CTT；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ TSD；≠ LDU；≠ FTX；≠ IPP；≠ TAI；≠ SFP；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`liquidity-consumption-proxy-shock-htf`。
