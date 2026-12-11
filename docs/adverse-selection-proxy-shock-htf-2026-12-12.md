# adverse-selection-proxy-shock-htf — Track2 Q2AP（非指標・逆向選擇）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ap-adverse-selection-proxy-shock-htf-a730`（stack on Q2AO／#528）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #521 ECP：**ZERO 0／24**
- #525 BAB：**PRESCREEN_FAIL 0／6**
- #528 QSP：**PRESCREEN_FAIL 0／6**

## 機制

- `r = close returns`；`persist[i] = sign(r[i−1]) · r[i]`（前一根方向延續）
- `asp_raw = mean(persist, look)`（Kyle 式永久衝擊／LP 逆向選擇代理）
- demean → AspFail／Clear／Both
- ≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`liquidity-dryup-proxy-shock-htf`。
