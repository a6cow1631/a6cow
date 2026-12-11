# wick-imbalance-proxy-shock-htf — Track2 Q2BT（非指標・影線失衡）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bt-wick-imbalance-proxy-shock-htf-a730`（stack on Q2BS／#641）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Token：**WKI**。

## 上游

- #640 VBP：**ZERO 0／24**
- #641 REP：**PASS_BELOW 1／24 ≈0.0139%/d**（claimable flat）

## 機制

- `up = H − max(O,C)`；`dn = min(O,C) − L`；`wi = (up − dn) / (H − L)`
- `wki = mean(wi, look)`；demean → WkiFail／Clear／Both
- ≠ BKP；≠ LCP；≠ IAS；≠ REP；≠ BAB；≠ ESP；≠ MOM；≠ VBP；≠ LFP；≠ QSL；≠ MQD；≠ SRS；≠ HSR；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ TAI；≠ TSD；≠ LDU；≠ SFP；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ FTX；≠ IPP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ quote-slope-htf；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`overlap-density-proxy-shock-htf`。
