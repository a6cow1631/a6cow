# book-pressure-proxy-shock-htf — Track2 Q2BP（非指標・簿壓）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bp-book-pressure-proxy-shock-htf-a730`（stack on Q2BO／#637）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #636 MQD：**PRESCREEN_FAIL 0／6**
- #637 QSL：**PRESCREEN_FAIL 0／6**（claimable flat）

## 機制

- `bp = 2·(close−L)/(H−L) − 1`（close 在 range 內位置＝簿壓；≠ IPP signed-TV）
- `bkp = mean(bp, look)`；demean → BkpFail／Clear／Both
- ≠ IPP；≠ LCP；≠ QSL；≠ MQD；≠ QAT；≠ ESP；≠ SRS；≠ HSR；≠ BAB；≠ MOM；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ LDU；≠ TAI；≠ TSD；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ SFP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ quote-slope-htf；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`liquidity-fragmentation-proxy-shock-htf`。
