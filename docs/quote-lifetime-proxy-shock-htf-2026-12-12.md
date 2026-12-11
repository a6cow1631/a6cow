# quote-lifetime-proxy-shock-htf — Track2 Q2BF（非指標・報價存活）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bf-quote-lifetime-proxy-shock-htf-a730`（stack on Q2BE／#600）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #592 CTT：**ZERO 0／24**
- #596 TSD：**ZERO 0／24**
- #600 IAS/IAP：**PRESCREEN_FAIL 0／6**

## 機制

- `noise = mean(|r|, look)`；`quiet` if `|r| < 0.5·noise`
- `life` = quiet run-length（loud 重置）
- `qlt = mean(life, look)`；demean → QltFail／Clear／Both
- ≠ IAS；≠ QSP；≠ QRI；≠ ASP；≠ HistVol；≠ TSD；≠ LDU；≠ MKO；≠ FTX；≠ IPP；≠ TAI；≠ CTT；≠ DRP；≠ SPP；≠ ECP；≠ BAB；≠ SFP；≠ LAR；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ cross-breadth；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`pin-risk-proxy-shock-htf`。
