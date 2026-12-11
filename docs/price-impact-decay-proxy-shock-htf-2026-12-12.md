# price-impact-decay-proxy-shock-htf — Track2 Q2BI（非指標・衝擊衰減）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bi-price-impact-decay-proxy-shock-htf-a730`（stack on Q2BH／#612）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #603 QLT/QLP：**PASS_BELOW 1／24 ≈0.0396%/日**
- #607 PRK/PRP：**PASS_BELOW 1／24 ≈0.0225%/日**
- #612 RSP：**PRESCREEN_FAIL 0／6**（claimable flat）

## 機制

- `H = max(2, look//8)`；`shock = r[i−H]`；`after = close[i]/close[i−H] − 1`
- `decay = 1 − after/shock`（1=全回撤；0=永久；<0=延續）
- `pid = mean(decay, look)`；demean → PidFail／Clear／Both
- ≠ RSP；≠ MKO；≠ LAR；≠ ASP；≠ BAB；≠ ECP；≠ SPP；≠ PRK；≠ QLT；≠ QSP；≠ QRI；≠ IAS；≠ TSD；≠ LDU；≠ FTX；≠ IPP；≠ TAI；≠ CTT；≠ DRP；≠ SFP；≠ HHR；≠ MOM；≠ SESSION_RANGE；≠ MEANREV_STAT；≠ BAR_PATTERN；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`effective-spread-proxy-shock-htf`。
