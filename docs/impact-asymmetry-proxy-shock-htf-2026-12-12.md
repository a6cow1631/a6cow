# impact-asymmetry-proxy-shock-htf — Track2 Q2BE（非指標・衝擊不對稱）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2be-impact-asymmetry-proxy-shock-htf-a730`（stack on Q2BD／#596）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #588 DRP：**PRESCREEN_FAIL 0／6**
- #592 CTT：**ZERO 0／24**
- #596 TSD：**ZERO 0／24**

## 機制

- `impact = |r| / TV`
- look 內：`λ_up = mean(impact|r>0)`；`λ_dn = mean(impact|r<0)`
- `ias = log(λ_up / λ_dn)`；demean → IasFail／Clear／Both
- ≠ TSD；≠ LDU；≠ MKO；≠ ASP；≠ FTX；≠ IPP；≠ TAI；≠ CTT；≠ DRP；≠ SPP；≠ QSP；≠ ECP；≠ QRI；≠ BAB；≠ SFP；≠ LAR；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`quote-lifetime-proxy-shock-htf`。
