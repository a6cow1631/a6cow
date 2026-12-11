# latency-arb-proxy-shock-htf — Track2 Q2AX（非指標・延遲套利）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ax-latency-arb-proxy-shock-htf-a730`（stack on Q2AW／#565）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #552 QIB：**ZERO 0／24**
- #557 TAI：**PRESCREEN_FAIL 0／6**
- #560 FTX：**PRESCREEN_FAIL 0／6**
- #565 MKO：**PRESCREEN_FAIL 0／6**

## 機制

- `r = close returns`；`fade = max(−sign(r_{t−1})·r_t, 0)`；`jump = |r_{t−1}|`
- `lar = jump · fade`（大跳後即逆轉＝陳舊報價／延遲套利殘差）
- `lar_raw = mean(lar, look)`；demean → LarFail／Clear／Both
- ≠ MKO；≠ ASP；≠ FTX；≠ IPP；≠ TAI；≠ QIB；≠ MSK；≠ LDU；≠ MOM；≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`session-fragmentation-proxy-shock-htf`。
