# cancel-to-trade-proxy-shock-htf — Track2 Q2BC（非指標・撤單／成交比）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bc-cancel-to-trade-proxy-shock-htf-a730`（stack on Q2BB／#588）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #582 QRI：**ZERO 0／24**
- #586 SPP：**PRESCREEN_FAIL 0／6**
- #588 DRP：**PRESCREEN_FAIL 0／6**

## 機制

- `w=(H−L)/close`；`r_abs=|Δc/c|`
- `cancel_share = 1 − min(1, r_abs/w)`（區間內未變成成交進度的殘餘）
- `ctt = mean(cancel_share, look)`；demean → CttFail／Clear／Both
- ≠ DRP；≠ ECP；≠ LDU；≠ SPP；≠ QSP；≠ TAI；≠ QRI；≠ BAB；≠ SFP；≠ LAR；≠ ASP；≠ MKO；≠ FTX；≠ IPP；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`trade-size-dispersion-proxy-shock-htf`。
