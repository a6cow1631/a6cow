# liquidity-fragmentation-proxy-shock-htf — Track2 Q2BQ（非指標・流動性碎片化）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bq-liquidity-fragmentation-proxy-shock-htf-a730`（stack on Q2BP／#638）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #637 QSL：**PRESCREEN_FAIL 0／6**
- #638 BKP：**PRESCREEN_FAIL 0／6**（claimable flat）

## 機制

- look 窗內 `share_i = TV_i / ΣTV`；`HHI = Σ share²`；`frag = 1 − HHI`（TV 跨 bar 碎片化；≠ SFP 小時 |r| HHI）
- demean → LfpFail／Clear／Both
- ≠ SFP；≠ TSD；≠ TAI；≠ LDU；≠ LCP；≠ BKP；≠ QSL；≠ MQD；≠ ESP；≠ SRS；≠ HSR；≠ BAB；≠ MOM；≠ SPP；≠ DRP；≠ PID；≠ RSP；≠ CTT；≠ ECP；≠ MKO；≠ LAR；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ FTX；≠ IPP；≠ HHR；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ quote-slope-htf；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`volume-burstiness-proxy-shock-htf`。
