# volume-burstiness-proxy-shock-htf — Track2 Q2BR（非指標・成交量突發）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2br-volume-burstiness-proxy-shock-htf-a730`（stack on Q2BQ／#639）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #638 BKP：**PRESCREEN_FAIL 0／6**
- #639 LFP：**PRESCREEN_FAIL 0／6**（claimable flat）

## 機制

- `Fano = var(TV, look) / max(mean(TV, look), ε)`（成交量突發／burstiness；≠ TAI 強度；≠ LFP 1−HHI）
- demean → VbpFail／Clear／Both
- ≠ TAI；≠ LFP；≠ TSD；≠ LDU；≠ SFP；≠ BKP；≠ LCP；≠ QSL；≠ MQD；≠ ESP；≠ SRS；≠ HSR；≠ BAB；≠ MOM；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ IPP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ quote-slope-htf；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`range-efficiency-proxy-shock-htf`。
