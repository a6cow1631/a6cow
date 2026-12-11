# queue-imbalance-proxy-shock-htf — Track2 Q2AT（非指標・隊列）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2at-queue-imbalance-proxy-shock-htf-a730`（stack on Q2AS／#547）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #530 ASP：**ZERO 0／24**
- #534 LDU：**PRESCREEN_FAIL 0／6**
- #542 IPP：**PRESCREEN_FAIL 0／6**
- #547 MSK：**PRESCREEN_FAIL 0／6**

## 機制

- `upper = high − max(open,close)`；`lower = min(open,close) − low`
- `qib = (lower − upper) / max(high−low, sig·|close|)`（影線不對稱＝隊列壓力代理）
- `qib_raw = mean(qib, look)`；demean → QibFail／Clear／Both
- ≠ MSK；≠ IPP；≠ LDU；≠ ASP；≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ MOM；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`trade-arrival-intensity-proxy-shock-htf`。
