# quote-revision-intensity-proxy-shock-htf — Track2 Q2AZ（非指標・報價修正強度）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2az-quote-revision-intensity-proxy-shock-htf-a730`（stack on Q2AY／#577）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #565 MKO：**PRESCREEN_FAIL 0／6**
- #570 LAR/LAP：**PRESCREEN_FAIL 0／6**
- #577 SFP：**PRESCREEN_FAIL 0／6**

## 機制

- `r = close returns`（close as mid proxy）
- `rev = |r|` if `sign(r)≠sign(r_prev)` else 0
- `qri = mean(rev, look)`；demean → QriFail／Clear／Both
- ≠ SFP；≠ LAR；≠ ASP；≠ MKO；≠ FTX；≠ TAI；≠ QSP；≠ SESSION_RANGE；≠ IPP；≠ QIB；≠ MSK；≠ LDU；≠ MOM；≠ BAB；≠ ECP；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`spread-persistence-proxy-shock-htf`。
