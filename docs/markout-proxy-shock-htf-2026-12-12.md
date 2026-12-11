# markout-proxy-shock-htf — Track2 Q2AW（非指標・markout）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2aw-markout-proxy-shock-htf-a730`（stack on Q2AV／#560）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #552 QIB：**ZERO 0／24**
- #557 TAI：**PRESCREEN_FAIL 0／6**
- #560 FTX：**PRESCREEN_FAIL 0／6**

## 機制

- `H = max(2, look//8)`；`side = sign(close[i−H]−open[i−H])`
- `mko = side · (close[i]/close[i−H] − 1)`（H 根 aggressor markout；≠ ASP lag-1）
- `mko_raw = mean(mko, look)`；demean → MkoFail／Clear／Both
- ≠ FTX；≠ ASP；≠ IPP；≠ TAI；≠ QIB；≠ MSK；≠ LDU；≠ MOM；≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`latency-arb-proxy-shock-htf`。
