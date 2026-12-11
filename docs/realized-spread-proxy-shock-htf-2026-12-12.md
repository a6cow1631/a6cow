# realized-spread-proxy-shock-htf — Track2 Q2BH（非指標・已實現點差）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bh-realized-spread-proxy-shock-htf-a730`（stack on Q2BG／#607）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #600 IAS/IAP：**PRESCREEN_FAIL 0／6**
- #603 QLT/QLP：**PASS_BELOW 1／24 ≈0.0396%/日**
- #607 PRK/PRP：**PASS_BELOW 1／24 ≈0.0225%/日**（claimable flat）

## 機制

- `mid = (H+L)/2`；`side = sign(close − mid)`
- `rs = 2 · side_lag · (mid − close_lag) / mid_lag`（因果 Huang–Stoll）
- `rsp = mean(rs, look)`；demean → RspFail／Clear／Both
- ≠ BAB；≠ ECP；≠ SPP；≠ MKO；≠ ASP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ TSD；≠ LDU；≠ FTX；≠ IPP；≠ TAI；≠ CTT；≠ DRP；≠ SFP；≠ LAR；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`price-impact-decay-proxy-shock-htf`。
