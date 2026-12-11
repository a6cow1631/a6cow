# bar-nesting-proxy-shock-htf — Track2 Q2BV（非指標・K線嵌套深度）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bv-bar-nesting-proxy-shock-htf-a730`（stack on Q2BU／#646）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #642 WKI：**PRESCREEN_FAIL 0／6**
- #646 OVD：**PRESCREEN_FAIL 0／6**（claimable flat）

## 機制

- `nest = max(0, min(H_lag−H, L−L_lag)) / max(H_lag−L_lag, ε)`（僅完全包在前棒內才 >0）
- `bnp = mean(nest, look)`；demean → BnpFail／Clear／Both
- ≠ OVD（部分重疊）；≠ session-overlap；≠ SPP；≠ REP；≠ WKI；≠ BAR_PATTERN catalog；≠ BKP；≠ LCP；≠ ESP；≠ BAB；≠ MOM；≠ VBP；≠ LFP；≠ QSL；≠ MQD；≠ SRS；≠ HSR；≠ DRP；≠ PID；≠ RSP；≠ TAI；≠ TSD；≠ LDU；≠ SFP；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ IPP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`outside-bar-proxy-shock-htf`。
