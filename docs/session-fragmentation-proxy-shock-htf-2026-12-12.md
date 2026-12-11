# session-fragmentation-proxy-shock-htf — Track2 Q2AY（非指標・時段碎片化）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ay-session-fragmentation-proxy-shock-htf-a730`（stack on Q2AX／#570）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #560 FTX：**PRESCREEN_FAIL 0／6**
- #565 MKO：**PRESCREEN_FAIL 0／6**
- #570 LAR/LAP：**PRESCREEN_FAIL 0／6**

## 機制

- `r = close returns`；`|r|` 按 UTC hour-of-day 分桶（look 窗內）
- `share_h = Σ|r|_h / Σ|r|`；`HHI = Σ share_h²`；`sfp = 1 − HHI`
- demean → SfpFail／Clear／Both
- ≠ LAR；≠ MKO；≠ ASP；≠ TAI；≠ SESSION_RANGE；≠ QSP；≠ FTX；≠ IPP；≠ QIB；≠ MSK；≠ LDU；≠ MOM；≠ BAB；≠ ECP；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`quote-revision-intensity-proxy-shock-htf`。
