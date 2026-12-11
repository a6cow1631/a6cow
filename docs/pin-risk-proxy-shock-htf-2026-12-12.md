# pin-risk-proxy-shock-htf — Track2 Q2BG（非指標・釘價風險）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bg-pin-risk-proxy-shock-htf-a730`（stack on Q2BF／#603）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #596 TSD：**ZERO 0／24**
- #600 IAS/IAP：**PRESCREEN_FAIL 0／6**
- #603 QLT/QLP：**PASS_BELOW 1／24 ≈0.0396%/日**（claimable flat）

## 機制

- `med = median(close, look)`；`band = 0.25 · mean((H−L)/close, look)`
- `pin = 1` if `|close−med|/close ≤ band` else 0
- `prk = mean(pin, look)`；demean → PrkFail／Clear／Both
- ≠ QLT；≠ QSP；≠ QRI；≠ ASP；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ IAS；≠ TSD；≠ LDU；≠ MKO；≠ FTX；≠ IPP；≠ TAI；≠ CTT；≠ DRP；≠ SPP；≠ ECP；≠ BAB；≠ SFP；≠ LAR；≠ HHR；≠ MOM；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`realized-spread-proxy-shock-htf`。
