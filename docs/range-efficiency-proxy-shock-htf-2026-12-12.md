# range-efficiency-proxy-shock-htf — Track2 Q2BS（非指標・區間效率）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bs-range-efficiency-proxy-shock-htf-a730`（stack on Q2BR／#640）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #639 LFP：**PRESCREEN_FAIL 0／6**
- #640 VBP：**ZERO 0／24**（claimable flat）

## 機制

- `eff = |close[i]−close[i−L]| / max(Σ(H−L), ε)`（淨位移／路徑區間；≠ LCP 單 bar body/range）
- demean → RepFail／Clear／Both
- ≠ LCP；≠ MOM；≠ VBP；≠ LFP；≠ BKP；≠ ESP；≠ BAB；≠ SRS；≠ HSR；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ TAI；≠ TSD；≠ LDU；≠ SFP；≠ QSL；≠ MQD；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ IPP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ quote-slope-htf；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`wick-imbalance-proxy-shock-htf`。
