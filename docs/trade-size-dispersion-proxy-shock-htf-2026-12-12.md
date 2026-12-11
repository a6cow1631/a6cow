# trade-size-dispersion-proxy-shock-htf — Track2 Q2BD（非指標・成交量離散）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bd-trade-size-dispersion-proxy-shock-htf-a730`（stack on Q2BC／#592）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #586 SPP：**PRESCREEN_FAIL 0／6**
- #588 DRP：**PRESCREEN_FAIL 0／6**
- #592 CTT：**ZERO 0／24**

## 機制

- `TV = tick_volume`
- `tsd = std(TV, look) / max(mean(TV, look), ε)`（CV 離散）
- demean → TsdFail／Clear／Both
- ≠ CTT；≠ TAI；≠ DRP；≠ LDU；≠ FTX；≠ IPP；≠ QSP；≠ SPP；≠ ECP；≠ QRI；≠ BAB；≠ SFP；≠ LAR；≠ ASP；≠ MKO；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`impact-asymmetry-proxy-shock-htf`。
