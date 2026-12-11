# depth-replenish-proxy-shock-htf — Track2 Q2BB（非指標・深度回補）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bb-depth-replenish-proxy-shock-htf-a730`（stack on Q2BA／#586）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #577 SFP：**PRESCREEN_FAIL 0／6**
- #582 QRI：**ZERO 0／24**
- #586 SPP：**PRESCREEN_FAIL 0／6**

## 機制

- `dlog = log(TV/TV_lag)`
- `reb = max(dlog,0)` if `dlog_lag<0` else 0（drain 後回補）
- `drp = mean(reb, look)`；demean → DrpFail／Clear／Both
- ≠ SPP；≠ LDU；≠ TAI；≠ IPP；≠ QRI；≠ QSP；≠ BAB；≠ ECP；≠ SFP；≠ LAR；≠ ASP；≠ MKO；≠ FTX；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`cancel-to-trade-proxy-shock-htf`。
