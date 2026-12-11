# overlap-density-proxy-shock-htf — Track2 Q2BU（非指標・區間重疊密度）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bu-overlap-density-proxy-shock-htf-a730`（stack on Q2BT／#642）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #641 REP：**PASS_BELOW 1／24 ≈0.0139%/d**
- #642 WKI：**PRESCREEN_FAIL 0／6**（claimable flat）

## 機制

- `ov = max(0, min(H,H_lag)−max(L,L_lag)) / max(0.5·((H−L)+(H_lag−L_lag)), ε)`
- `ovd = mean(ov, look)`；demean → OvdFail／Clear／Both
- ≠ session-overlap；≠ SPP；≠ REP；≠ WKI；≠ BKP；≠ LCP；≠ ESP；≠ BAB；≠ MOM；≠ VBP；≠ LFP；≠ QSL；≠ MQD；≠ SRS；≠ HSR；≠ DRP；≠ PID；≠ RSP；≠ TAI；≠ TSD；≠ LDU；≠ SFP；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ IPP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ quote-slope-htf；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`bar-nesting-proxy-shock-htf`。
