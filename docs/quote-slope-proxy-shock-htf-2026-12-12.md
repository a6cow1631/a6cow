# quote-slope-proxy-shock-htf — Track2 Q2BO（非指標・報價斜率陡化）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bo-quote-slope-proxy-shock-htf-a730`（stack on Q2BN／#636）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Token：**QSL**（≠ exhausted **QSP**=quote-staleness）。

## 上游

- #634 SRS：**ZERO 0／24**
- #636 MQD：**PRESCREEN_FAIL 0／6**（claimable flat）

## 機制

- `λ = ((H−L)/mid) / max(log1p(TV), ε)`；`dλ = λ − λ_lag`（斜率陡化，≠ quote-slope-htf level）
- `qsl = mean(dλ, look)`；demean → QslFail／Clear／Both
- ≠ quote-slope-htf；≠ QSP；≠ MQD；≠ QRI；≠ QLT；≠ ESP；≠ SRS；≠ HSR；≠ LCP；≠ BAB；≠ MOM；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ LDU；≠ TAI；≠ TSD；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ IAS；≠ FTX；≠ IPP；≠ SFP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`book-pressure-proxy-shock-htf`。
