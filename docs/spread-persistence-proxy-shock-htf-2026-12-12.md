# spread-persistence-proxy-shock-htf — Track2 Q2BA（非指標・點差持續）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ba-spread-persistence-proxy-shock-htf-a730`（stack on Q2AZ／#582）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #570 LAR/LAP：**PRESCREEN_FAIL 0／6**
- #577 SFP：**PRESCREEN_FAIL 0／6**
- #582 QRI：**ZERO 0／24**

## 機制

- `w = (H−L)/close`（相對點差／區間 proxy）
- `prod = w · w_lag1`；`spp = mean(prod, look)`；demean → SppFail／Clear／Both
- ≠ QRI；≠ BAB；≠ ECP；≠ QSP；≠ SFP；≠ LAR；≠ ASP；≠ MKO；≠ FTX；≠ TAI；≠ SESSION_RANGE；≠ IPP；≠ QIB；≠ MSK；≠ LDU；≠ MOM；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`depth-replenish-proxy-shock-htf`。
