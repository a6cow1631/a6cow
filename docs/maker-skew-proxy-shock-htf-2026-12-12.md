# maker-skew-proxy-shock-htf — Track2 Q2AS（非指標・掛單偏斜）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2as-maker-skew-proxy-shock-htf-a730`（stack on Q2AR／#542）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #530 ASP：**ZERO 0／24**
- #534 LDU：**PRESCREEN_FAIL 0／6**
- #542 IPP：**PRESCREEN_FAIL 0／6**

## 機制

- `clv = (2·close − high − low) / max(high − low, sig·|close|)` ∈ [-1,1]
- `msk_raw = mean(clv, look)`（收盤在區間內位置＝maker 報價偏斜代理）
- demean → MskFail／Clear／Both
- ≠ IPP；≠ LDU；≠ ASP；≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ MOM；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`queue-imbalance-proxy-shock-htf`。
